#!/usr/bin/env python3
"""檢查 KubeJS script 有沒有踩到 Rhino 的 `redeclaration of var`。

規則來源：docs/collaboration/VERIFIED_FORMATS.md 的 Rhino 段落。函式「裡面」只要有箭頭函式
（巢狀在裡面的一般 function 裡的也算），宣告在 if／else／for／while／try 或單獨 `{ }` 區塊裡的
`const`，執行到就會丟 `redeclaration of var`。dedicated server 啟動時看不到，
要等事件真的觸發才會爆，所以在 PR 階段靜態擋下。

2026-12-10 用 pack 的 rhino-forge-2001.2.3-build.10 直接跑探針確認的邊界（每種寫法呼叫兩次）：
- 會爆：if／else／for 本體／while／try／switch 的 `case x: { }`／單獨 `{ }` 裡的 `const`（含解構）；
  檔案最外層的區塊 `const`（載入時就爆）。
- 不會爆：`let`、`for (let/const x ...)` 迴圈開頭、`catch (e) { }` 裡的 `const`、
  `switch` 的 `case` 後面沒有大括號的 `const`、箭頭函式本身沒有再包箭頭函式。

2026-12-11 推翻了最後一條：KubeJS 裡 `ForgeEvents.onEvent(..., event => { try { const stack = ... } })`
和 `PlayerEvents.tick(event => { try { const player = ... } })` 的 callback 裡面沒有箭頭函式，
第一次觸發正常，之後每次都丟 `redeclaration of var`（eg_guild_gear_sockets.js、
eg_guild_gear_affix_lock.js）。所以另外加一條保守規則：callback 本體（箭頭函式或 function 運算式）
裡，if／else／for／while／try／catch 或單獨 `{ }` 等巢狀區塊中不准用 `const`／`let` 宣告，
不管裡面有沒有箭頭函式。

做法：不用 JS parser，自己切 token（跳過字串、樣板字串、註解與 regex），
再用大括號堆疊判斷每個 `{` 是函式本體、控制區塊還是物件字面量。

修法：把 `const`／`let` 移到函式最外層，或把那段邏輯抽到不含箭頭函式的一般 `function`。
callback 的情況：把邏輯抽到具名的一般 function，callback 只負責呼叫（外面包 try/catch）。

另一條規則（2026-12-11 加）：KubeJS 不會把某些原版 Minecraft／Forge 方法名稱重新對應，
執行時會丟 TypeError 或 AbstractMethodError，而且常被 try/catch 吞掉，看起來像「沒效果」。
`players()` 也會失敗，原因是被 KubeJS 的同名屬性蓋掉（2026-12-20 加）。
已知會失敗的方法列在 UNMAPPED_METHODS，抓 `.方法名(` 的呼叫（註解與字串裡的不算）。

第三條規則（2026-12-19 加）：`event.cancel()`（以及 `success`、`exit`，帶不帶值都一樣）靠丟
`dev.latvian.mods.kubejs.event.EventExit` 結束 handler。寫在 `try { }` 裡，例外被自己的 catch
接住，事件沒有取消，後面的程式也被跳過。這個坑 2026-12-08 就寫進 VERIFIED_FORMATS.md，
卻又在 kubejs/server_scripts/eg_guild_repair.js（#310）重犯：`rbRepair` 裡的 `event.cancel()`
在 callback 的 try 裡被呼叫，公會維修台一直沒反應，直到 2026-12-19 的 smoke test 才發現。
所以除了字面上在 try 本體裡的呼叫，也抓「同檔案的具名 function 會結束事件，又在 try 裡被呼叫」。
修法：把 `cancel()` 移到 try/catch 後面，例如 handler 最後一行 `if (handled) event.cancel()`。

第四條規則（2026-12-23 加）：同一類 script（startup／server／client 各自一類）共用一個 scope，
所以兩個檔案的最上層不能宣告同名的 `const`／`let`／`var`／`function`。2026-12-21 `const LAPIS`
和 `function skRally` 都跟別的檔案撞過。修法：名稱加上該檔案自己的前綴。
只給單一檔案當參數時，只會跟同時給的檔案比對。

第五條規則（2026-12-23 加）：這個 Rhino 沒有 `Math.PI`（是 undefined），算出來的 NaN 不會報錯。
Ch5 火龍的召喚位置因此變成 NaN 而沒有飛來，公會櫃台的 NPC 也因此一律面向南方。
程式碼裡用到就報錯（樣板字串的 `${ }` 裡也算，註解與字串裡的不算）。修法：寫常數。
`Math.E`、`Math.SQRT2` 等其他常數還沒驗證是否存在，先不擋；確認後加進 UNDEFINED_MATH_CONSTANTS。

第六條規則（2027-01-02 加）：`for`／`while`／`do` 迴圈本體裡的 `const`，每一圈都停在第一圈的值，
沒有任何錯誤訊息（用探針確認，迴圈裡的 if／try 區塊也算）。銃士的狙擊套因此從 2026-12-04 起
都沒有隱匿效果，前哨站的供電座也多扣過電。`for (const x of ...)` 開頭的宣告與迴圈裡另外寫的函式不受影響。
修法：改用 `let`，或把整圈的內容抽成函式。

用法：python3 scripts/check_kubejs_rhino.py [檔案或資料夾 ...]
（不給參數時掃 kubejs/startup_scripts、server_scripts、client_scripts）
"""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIRS = [
    ROOT / "kubejs" / "startup_scripts",
    ROOT / "kubejs" / "server_scripts",
    ROOT / "kubejs" / "client_scripts",
]

# `(` 前面是這些關鍵字時，`) {` 是控制區塊，不是函式本體。
CONTROL_PAREN_KEYWORDS = {"if", "for", "while", "catch", "switch", "with"}
# 這些關鍵字後面直接接 `{`，也是控制區塊。
CONTROL_BARE_KEYWORDS = {"else", "try", "finally", "do"}
# 這些大括號不算區塊：探針確認 `catch` 本體與 `switch` 本體（case 沒有自己的大括號時）裡的 const 正常。
TRANSPARENT_PAREN_KEYWORDS = {"catch", "switch"}
# 前一個 token 是這些時，`/` 是 regex 的開頭，不是除號。
REGEX_PRECEDING_KEYWORDS = {
    "return", "typeof", "instanceof", "in", "of", "new", "delete", "void",
    "throw", "case", "do", "else", "yield", "await",
}

# `function` 前面是這些時，它是 function 運算式（例如傳給事件的 callback），不是宣告。
EXPRESSION_BEFORE_FUNCTION = {
    "=", "(", ",", ":", "?", "[", "!", "&&", "||", "??", "=>",
    "return", "new", "typeof", "void", "yield", "await",
}

# KubeJS 執行時叫不到的原版方法：方法名稱 → (建議替代寫法, 發現日期與來源)。
# 新踩到的坑加在這裡就好。
UNMAPPED_METHODS = {
    "getItemBySlot": (
        "用 `mob.getAllSlots()` 逐一讀裝備欄",
        "2026-12-11 #230，AbstractMethodError",
    ),
    "getTag": (
        "讀 KubeJS 的 `stack.nbt`（參考 eg_guild_gear_sockets.js 的 gsGunChapter）",
        "2026-12-11 #236，TypeError 叫不到方法",
    ),
    "getGameTime": (
        "改用 `level.getTime()`",
        "2026-12-24 料理增益，TypeError: Cannot find function getGameTime in object ServerLevel",
    ),
    # 這個不是名稱沒對應：KubeJS 的 getPlayers() 讓 players 變成清單屬性，蓋掉同名的原版方法。
    "players": (
        "改用 `level.getPlayers()`",
        "2026-12-20 #321，TypeError: Cannot call property players",
    ),
}

# 這個 Rhino 的 Math 沒有的常數：名稱 → 建議寫的常數。只放在 server 上印出來確認過的。
UNDEFINED_MATH_CONSTANTS = {
    "PI": "57.29578 或 6.283185",
}

# KubeJS 2001 的 EventJS 裡靠丟 EventExit 結束 handler 的方法（帶不帶值都一樣），
# 2026-12-19 用 javap 查 kubejs-forge-2001.6.5-build.26.jar 確認。
EVENT_EXIT_METHODS = {"cancel", "success", "exit"}
# 接收者名稱像事件才算：`event`、`e`、`ev`、`evt`，或以 event 結尾（`hurtEvent`）。
EVENT_RECEIVER_RE = re.compile(r"^(e|ev|evt|\w*event)$", re.IGNORECASE)

IDENT_RE = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*")
NUMBER_RE = re.compile(r"\d[\w.]*")
PUNCT = ["=>", "...", "===", "!==", "**=", "<<=", ">>=", ">>>=", ">>>",
         "==", "!=", "<=", ">=", "&&", "||", "??", "?.", "++", "--", "+=",
         "-=", "*=", "/=", "%=", "&=", "|=", "^=", "**", "<<", ">>"]


class Token:
    __slots__ = ("kind", "value", "line")

    def __init__(self, kind, value, line):
        self.kind = kind  # ident / num / str / punct
        self.value = value
        self.line = line


def tokenize(src):
    """切出 token；字串、樣板字串與 regex 都收成一個 'str' token，註解直接丟掉。"""
    tokens = []
    i, n, line = 0, len(src), 1
    # 每個元素是一層樣板字串 `${ }` 裡目前的大括號深度。
    template_stack = []

    def prev_allows_regex():
        if not tokens:
            return True
        t = tokens[-1]
        if t.kind in ("num", "str"):
            return False
        if t.kind == "ident":
            return t.value in REGEX_PRECEDING_KEYWORDS
        return t.value not in (")", "]", "}")

    def scan_template(i, line):
        """從樣板字串內容的位置開始，掃到結尾的 ` 或 ${。回傳 (新位置, 行號, 是否停在 ${)。"""
        while i < n:
            c = src[i]
            if c == "\\":
                if i + 1 < n and src[i + 1] == "\n":
                    line += 1
                i += 2
                continue
            if c == "\n":
                line += 1
            if c == "`":
                return i + 1, line, False
            if c == "$" and i + 1 < n and src[i + 1] == "{":
                return i + 2, line, True
            i += 1
        return i, line, False

    while i < n:
        c = src[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c in " \t\r\f\v﻿":
            i += 1
            continue
        if src.startswith("//", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            line += src.count("\n", i, j)
            i = j
            continue
        if c in "'\"":
            start_line = line
            j = i + 1
            while j < n and src[j] != c and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            tokens.append(Token("str", src[i:j + 1], start_line))
            i = j + 1
            continue
        if c == "`":
            start_line = line
            i, line, in_expr = scan_template(i + 1, line)
            tokens.append(Token("str", "`", start_line))
            if in_expr:
                template_stack.append(0)
            continue
        if c == "/" and prev_allows_regex():
            j = i + 1
            in_class = False
            while j < n and src[j] != "\n":
                if src[j] == "\\":
                    j += 2
                    continue
                if src[j] == "[":
                    in_class = True
                elif src[j] == "]":
                    in_class = False
                elif src[j] == "/" and not in_class:
                    break
                j += 1
            j += 1
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            tokens.append(Token("str", "/regex/", line))
            i = j
            continue
        m = IDENT_RE.match(src, i)
        if m:
            tokens.append(Token("ident", m.group(), line))
            i = m.end()
            continue
        m = NUMBER_RE.match(src, i)
        if m:
            tokens.append(Token("num", m.group(), line))
            i = m.end()
            continue
        if template_stack:
            if c == "{":
                template_stack[-1] += 1
            elif c == "}":
                if template_stack[-1] == 0:
                    # `${ }` 結束，回到樣板字串內容。
                    template_stack.pop()
                    i, line, in_expr = scan_template(i + 1, line)
                    if in_expr:
                        template_stack.append(0)
                    continue
                template_stack[-1] -= 1
        for p in PUNCT:
            if src.startswith(p, i):
                tokens.append(Token("punct", p, line))
                i += len(p)
                break
        else:
            tokens.append(Token("punct", c, line))
            i += 1
    return tokens


class Func:
    __slots__ = ("has_arrow", "line", "is_callback")

    def __init__(self, line, is_callback=False):
        # 只看函式「裡面」有沒有箭頭函式；箭頭函式本身不算（探針：沒有內層箭頭的箭頭函式正常）。
        self.has_arrow = False
        self.line = line
        # 箭頭函式或 function 運算式（例如傳給 KubeJS 事件的 callback），不是具名的 function 宣告。
        self.is_callback = is_callback


def check_source(src):
    """回傳違規清單：(規則, 行號, 關鍵字, 變數名, 函式開始行號；0 代表檔案最外層)。

    規則 'arrow'：區塊裡的 const，所在函式裡面含有箭頭函式。
    規則 'callback'：callback 本體的巢狀區塊（含 catch）裡的 const／let。
    """
    tokens = tokenize(src)
    # 大括號堆疊：('func', Func) / ('block', None) / ('catch', None) / ('object', None)；
    # 'catch' 是 catch 本體：舊規則當透明，callback 規則當區塊。
    # 最底層是代表檔案最外層的假函式（最外層的區塊 const 在載入時就會爆）。
    braces = [("func", Func(0))]
    # 小括號堆疊：記錄 `(` 前面的 token，用來判斷 `) {` 是控制區塊還是函式本體。
    parens = []
    # 剛關掉的 `)` 前面是什麼。
    last_paren_opener = None
    candidates = []  # (Func, line, name)
    callback_hits = []  # (line, keyword, name, func line)

    def enclosing_funcs():
        return [b[1] for b in braces if b[0] == "func"]

    for idx, tok in enumerate(tokens):
        prev = tokens[idx - 1] if idx > 0 else None
        v = tok.value

        if tok.kind == "punct" and v == "(":
            parens.append((prev.value if prev is not None else None, idx))
            continue
        if tok.kind == "punct" and v == ")":
            last_paren_opener, last_paren_idx = parens.pop() if parens else (None, None)
            continue

        if tok.kind == "punct" and v == "=>":
            # 所有外層函式都算「含箭頭函式」。有大括號的箭頭函式本體在下一個 `{` 建立；
            # 沒有大括號的箭頭函式（`x => expr`）裡不可能有 const，不用另外追蹤。
            for f in enclosing_funcs():
                f.has_arrow = True
            continue

        if tok.kind == "punct" and v == "{":
            kind = _classify_brace(tokens, idx, last_paren_opener)
            if kind == "func":
                is_cb = prev.value == "=>" or _is_function_expression(tokens, last_paren_idx)
                braces.append(("func", Func(tok.line, is_cb)))
            else:
                braces.append((kind, None))
            continue

        if tok.kind == "punct" and v == "}":
            if len(braces) > 1:
                braces.pop()
            continue

        if tok.kind == "ident" and v in ("const", "let"):
            nxt = tokens[idx + 1] if idx + 1 < len(tokens) else None
            if nxt is None:
                continue
            # `let` 也可能是變數名（`let = 1`、`let.x`）；後面接識別字或解構才算宣告。
            if not (nxt.kind == "ident" or nxt.value in ("{", "[")):
                continue
            name = nxt.value if nxt.kind == "ident" else "{…}" if nxt.value == "{" else "[…]"
            # callback 規則：最近的函式是 callback，且中間隔著任何區塊（含 catch 本體）。
            cb_block = False
            for kind, obj in reversed(braces):
                if kind == "func":
                    if cb_block and obj.is_callback:
                        callback_hits.append((tok.line, v, name, obj.line))
                    break
                if kind in ("block", "catch"):
                    cb_block = True
            if v != "const":
                continue
            # 找最近的函式，以及它和宣告之間有沒有控制區塊。
            in_block = False
            func = None
            for kind, obj in reversed(braces):
                if kind == "func":
                    func = obj
                    break
                if kind == "block":
                    in_block = True
            # `for (const x of ...)` 的迴圈開頭在小括號裡，探針確認正常，這裡自然不會算進區塊。
            if func is not None and in_block:
                candidates.append((func, tok.line, name))

    hits = {(line, name): ("callback", line, kw, name, fl) for line, kw, name, fl in callback_hits}
    for func, line, name in candidates:
        if func.has_arrow and (line, name) not in hits:
            hits[(line, name)] = ("arrow", line, "const", name, func.line)
    return sorted(hits.values(), key=lambda h: h[1])


def check_unmapped_methods(src):
    """回傳 (行號, 方法名) 清單：`.方法名(` 或 `?.方法名(` 呼叫了 UNMAPPED_METHODS 裡的方法。

    tokenizer 已經丟掉註解、把字串收成一個 token，所以註解和字串裡提到的名稱不會誤報。
    """
    tokens = tokenize(src)
    hits = []
    for idx in range(1, len(tokens) - 1):
        tok = tokens[idx]
        if tok.kind != "ident" or tok.value not in UNMAPPED_METHODS:
            continue
        if tokens[idx - 1].value in (".", "?.") and tokens[idx + 1].value == "(":
            hits.append((tok.line, tok.value))
    return hits


def check_undefined_math(src):
    """回傳 (行號, 常數名) 清單：程式碼裡用了 `Math.常數名`，而這個 Rhino 沒有那個常數。"""
    tokens = tokenize(src)
    hits = []
    for idx in range(2, len(tokens)):
        tok = tokens[idx]
        if tok.kind != "ident" or tok.value not in UNDEFINED_MATH_CONSTANTS:
            continue
        if tokens[idx - 1].value in (".", "?.") and tokens[idx - 2].value == "Math":
            hits.append((tok.line, tok.value))
    return hits


def check_loop_const(src):
    """回傳 (行號, 變數名) 清單：迴圈本體裡的 `const`，中間沒有隔著函式。"""
    tokens = tokenize(src)
    braces = []  # 'loop'、'func' 或其他
    parens = []
    last_paren_opener = None
    hits = []
    for idx, tok in enumerate(tokens):
        prev = tokens[idx - 1] if idx > 0 else None
        if tok.kind == "punct" and tok.value == "(":
            parens.append(prev.value if prev is not None else None)
        elif tok.kind == "punct" and tok.value == ")":
            last_paren_opener = parens.pop() if parens else None
        elif tok.kind == "punct" and tok.value == "{":
            kind = _classify_brace(tokens, idx, last_paren_opener)
            after_loop = prev is not None and (prev.value == ")" and last_paren_opener in ("for", "while") or prev.kind == "ident" and prev.value == "do")
            braces.append("loop" if kind == "block" and after_loop else kind)
        elif tok.kind == "punct" and tok.value == "}":
            if braces:
                braces.pop()
        elif tok.kind == "ident" and tok.value == "const" and not (prev is not None and prev.value == "("):
            inner = next((b for b in reversed(braces) if b in ("loop", "func")), None)
            if inner == "loop":
                name = tokens[idx + 1].value if idx + 1 < len(tokens) else "?"
                hits.append((tok.line, "{ … }" if name in ("{", "[") else name))
    return hits


def _classify_brace(tokens, idx, last_paren_opener):
    """`{` 是函式本體（'func'）、控制區塊（'block'）、catch 本體（'catch'）還是物件字面量（'object'）。

    last_paren_opener：`{` 前面若是 `)`，那組小括號的 `(` 前面是什麼 token。
    """
    prev = tokens[idx - 1] if idx > 0 else None
    if prev is None or prev.value in (";", "{", "}"):
        return "block"
    if prev.value == "=>":
        return "func"
    if prev.value == ")":
        if last_paren_opener == "catch":
            return "catch"
        if last_paren_opener in TRANSPARENT_PAREN_KEYWORDS:
            return "object"
        if last_paren_opener in CONTROL_PAREN_KEYWORDS:
            return "block"
        return "func"
    if prev.kind == "ident" and prev.value in CONTROL_BARE_KEYWORDS:
        return "block"
    if prev.value == ":" and _after_case_label(tokens, idx - 1):
        return "block"  # switch 的 `case x: { ... }`
    if prev.kind == "ident" and prev.value not in REGEX_PRECEDING_KEYWORDS:
        # `class X {`、`X extends Y {` 之類，或標籤後的區塊。當作不透明的區塊處理。
        return "object" if idx >= 2 and tokens[idx - 2].value in ("class", "extends") else "block"
    return "object"


def check_event_exit_in_try(src):
    """回傳 (行號, 方法名, 經由的函式名稱或 None) 清單：在 `try { }` 本體裡結束事件。

    KubeJS 2001 的 EventJS.cancel／success／exit（帶不帶值都一樣）靠丟 EventExit 結束 handler，
    在 try 裡會被自己的 catch 接住。兩種情況都抓：
    - 直接：`event.cancel()` 在字面上位於某個 `try { }` 本體裡（不管中間隔了幾層區塊或 callback）。
    - 間接：同一個檔案裡的具名 function 宣告（可以再經過其他 function）會結束事件，
      而它在 `try { }` 本體裡被呼叫（#310 的 rbRepair 就是這樣）。
    `try` 後面、catch／finally 裡的呼叫不算。只看接收者名稱像事件的呼叫（EVENT_RECEIVER_RE），
    避免把排程任務之類的 `.cancel()` 誤報。跨檔案呼叫的 helper 抓不到。
    """
    tokens = tokenize(src)
    # 大括號堆疊：(kind, 是否 try 本體, 具名 function 宣告的名稱或 None)。
    braces = []
    parens = []
    last_paren_opener = None
    last_paren_idx = None
    direct = []  # (line, method)
    exits_in = {}  # 函式名稱 → 第一個結束事件的方法名
    calls_in = {}  # 函式名稱 → 它呼叫的名稱集合
    calls_in_try = []  # (line, 被呼叫的名稱)

    def in_try():
        return any(b[1] for b in braces)

    def current_func():
        for _, _, name in reversed(braces):
            if name:
                return name
        return None

    for idx, tok in enumerate(tokens):
        prev = tokens[idx - 1] if idx > 0 else None
        nxt = tokens[idx + 1] if idx + 1 < len(tokens) else None
        v = tok.value
        if tok.kind == "punct" and v == "(":
            parens.append((prev.value if prev is not None else None, idx))
            continue
        if tok.kind == "punct" and v == ")":
            last_paren_opener, last_paren_idx = parens.pop() if parens else (None, None)
            continue
        if tok.kind == "punct" and v == "{":
            kind = _classify_brace(tokens, idx, last_paren_opener)
            is_try = prev is not None and prev.kind == "ident" and prev.value == "try"
            name = None
            if kind == "func" and prev is not None and prev.value == ")" and last_paren_idx is not None:
                j = last_paren_idx - 1
                if (j >= 1 and tokens[j].kind == "ident" and tokens[j - 1].value == "function"
                        and not _is_function_expression(tokens, last_paren_idx)):
                    name = tokens[j].value
            braces.append((kind, is_try, name))
            continue
        if tok.kind == "punct" and v == "}":
            if braces:
                braces.pop()
            continue
        if tok.kind != "ident" or nxt is None or nxt.value != "(":
            continue
        if (v in EVENT_EXIT_METHODS and prev is not None and prev.value in (".", "?.")
                and idx >= 2 and tokens[idx - 2].kind == "ident"
                and EVENT_RECEIVER_RE.match(tokens[idx - 2].value)):
            if in_try():
                direct.append((tok.line, v))
            else:
                func = current_func()
                if func:
                    exits_in.setdefault(func, v)
            continue
        if prev is not None and prev.value in (".", "?.", "function"):
            continue
        func = current_func()
        if func:
            calls_in.setdefault(func, set()).add(v)
        if in_try():
            calls_in_try.append((tok.line, v))

    # 會結束事件的函式：自己結束，或呼叫了會結束事件的函式（取到不再增加為止）。
    changed = True
    while changed:
        changed = False
        for func, callees in calls_in.items():
            if func in exits_in:
                continue
            for callee in callees:
                if callee in exits_in:
                    exits_in[func] = exits_in[callee]
                    changed = True
                    break
    hits = [(line, method, None) for line, method in direct]
    hits += [(line, exits_in[name], name) for line, name in calls_in_try if name in exits_in]
    return sorted(hits)


def _is_function_expression(tokens, open_paren_idx):
    """`) {` 的 `(` 是不是 function 運算式（`function (…) {`、`x = function foo(…) {`）的參數列。

    前面要是會接運算式的符號（`=`、`(`、`,`、`:`、`return` 等）才算。repo 不寫分號，所以
    不能用「前面不是 `;`」判斷：上一行結尾的 regex 或 `)` 後面換行接的 `function` 是宣告。
    物件的方法簡寫也不算。
    """
    if open_paren_idx is None:
        return False
    j = open_paren_idx - 1
    if j >= 0 and tokens[j].kind == "ident" and tokens[j].value != "function":
        j -= 1  # 函式名稱
    if j < 0 or tokens[j].value != "function":
        return False
    before = tokens[j - 1] if j > 0 else None
    return before is not None and before.value in EXPRESSION_BEFORE_FUNCTION


def _after_case_label(tokens, colon_idx):
    """`:` 是不是 `case x:`／`default:` 的冒號（往回找到同一行的 case／default）。"""
    j = colon_idx - 1
    depth = 0
    while j >= 0:
        t = tokens[j]
        if t.value in (")", "]"):
            depth += 1
        elif t.value in ("(", "["):
            depth -= 1
        elif depth == 0 and t.value in (";", "{", "}", "?", ":"):
            return False
        elif depth == 0 and t.kind == "ident" and t.value in ("case", "default"):
            return True
        j -= 1
    return False


def top_level_names(src):
    """回傳 [(名稱, 行號)]：檔案最上層（不在任何括號裡）宣告的 const／let／var／function。

    解構（`const { a, b: c } = ...`）取實際綁定的名稱；`let a = 1, b = 2` 兩個都算。
    """
    tokens = tokenize(src)
    names = []
    depth = 0
    declaring = False  # 正在一個 const／let／var 陳述句裡，最上層的逗號後面是下一個名稱
    idx = 0
    while idx < len(tokens):
        tok = tokens[idx]
        nxt = tokens[idx + 1] if idx + 1 < len(tokens) else None
        if tok.kind == "punct" and tok.value in ("(", "[", "{"):
            depth += 1
        elif tok.kind == "punct" and tok.value in (")", "]", "}"):
            depth -= 1
        elif depth == 0 and nxt is not None:
            if tok.kind == "punct" and tok.value == ";":
                declaring = False
            elif tok.kind == "ident" and tok.value == "function" and nxt.kind == "ident":
                prev = tokens[idx - 1].value if idx else None
                if prev not in EXPRESSION_BEFORE_FUNCTION:
                    names.append((nxt.value, nxt.line))
                    declaring = False
            elif (tok.kind == "ident" and tok.value in ("const", "let", "var")) or (declaring and tok.value == ","):
                declaring = True
                if nxt.kind == "ident":
                    names.append((nxt.value, nxt.line))
                elif nxt.value in ("{", "["):
                    idx = _destructured_names(tokens, idx + 1, names)
        idx += 1
    return names


def _destructured_names(tokens, start, names):
    """從解構的開頭括號掃到對應的結尾，把綁定的名稱加進 names，回傳結尾的位置。"""
    depth = 0
    for idx in range(start, len(tokens)):
        tok = tokens[idx]
        if tok.value in ("{", "[") and tok.kind == "punct":
            depth += 1
        elif tok.value in ("}", "]") and tok.kind == "punct":
            depth -= 1
            if depth == 0:
                return idx
        elif tok.kind == "ident" and tokens[idx + 1].value in (",", "}", "]", "="):
            if tokens[idx - 1].value in ("{", "[", ",", ":", "..."):
                names.append((tok.value, tok.line))
    return len(tokens) - 1


def check_shared_names(sources):
    """sources：[(路徑, 內容)]。回傳 [(路徑, 行號, 名稱, 先宣告的路徑, 行號)]，只比同一類的不同檔案。"""
    seen = {}  # (哪一類, 名稱) → (路徑, 行號)
    hits = []
    for path, src in sources:
        kind = next((p for p in reversed(path.resolve().parts) if p.endswith("_scripts")), str(path.resolve().parent))
        for name, line in top_level_names(src):
            first = seen.setdefault((kind, name), (path, line))
            if first[0] != path:
                hits.append((path, line, name, *first))
    return hits


def iter_files(args):
    if args:
        for a in args:
            p = Path(a)
            if p.is_dir():
                yield from sorted(p.rglob("*.js"))
            else:
                yield p
        return
    for d in DEFAULT_DIRS:
        if d.is_dir():
            yield from sorted(d.rglob("*.js"))


def main(argv):
    failures = 0
    method_failures = 0
    exit_failures = 0
    math_failures = 0
    loop_failures = 0
    sources = []
    for path in iter_files(argv[1:]):
        src = path.read_text(encoding="utf-8")
        sources.append((path, src))
        try:
            rel = path.resolve().relative_to(ROOT)
        except ValueError:
            rel = path
        for rule, line, kw, name, func_line in check_source(src):
            failures += 1
            if rule == "callback":
                print(
                    f"{rel}:{line}: callback（第 {func_line} 行開始）的巢狀區塊裡宣告了 `{kw} {name}`，"
                    f"KubeJS 第二次觸發起會丟 redeclaration of var。把邏輯抽到具名的一般 function，"
                    f"callback 只負責呼叫（try/catch 包住那一行呼叫）。"
                )
                continue
            where = "檔案最外層" if func_line == 0 else f"從第 {func_line} 行開始的函式"
            print(
                f"{rel}:{line}: 區塊裡的 `const {name}`，所在的{where}含有箭頭函式，"
                f"Rhino 會丟 redeclaration of var。把它移到函式最外層，"
                f"或把這段邏輯抽到不含箭頭函式的一般 function。"
            )
        for line, method in check_unmapped_methods(src):
            method_failures += 1
            fix, source = UNMAPPED_METHODS[method]
            print(
                f"{rel}:{line}: 呼叫了 `.{method}(`，KubeJS 裡叫不到這個原版方法，"
                f"執行時會失敗（常被 try/catch 吞掉，看起來像沒效果）。{fix}。來源：{source}。"
            )
        for line, method, via in check_event_exit_in_try(src):
            exit_failures += 1
            how = f"`event.{method}()`" if via is None else f"`{via}()`（裡面會呼叫 `event.{method}()`）"
            print(
                f"{rel}:{line}: 在 try 本體裡呼叫了 {how}，它會丟 EventExit，被自己的 catch 接住，"
                f"事件不會被取消，後面的程式也被跳過。把 `{method}()` 移到 try/catch 後面"
                f"（例如 handler 最後一行 `if (handled) event.{method}()`）。"
                f"見 docs/collaboration/VERIFIED_FORMATS.md 提到 EventExit 的那一條。"
            )
        for line, name in check_undefined_math(src):
            math_failures += 1
            print(
                f"{rel}:{line}: 這個 Rhino 沒有 Math.{name}，會算出 NaN，"
                f"請寫常數，例如 {UNDEFINED_MATH_CONSTANTS[name]}。"
            )
        for line, name in check_loop_const(src):
            loop_failures += 1
            print(
                f"{rel}:{line}: 迴圈裡的 `const {name}` 每一圈都會停在第一圈的值，而且不會報錯。"
                f"改用 `let`，或把整圈的內容抽成函式。"
            )
    shared = check_shared_names(sources)
    for path, line, name, first_path, first_line in shared:
        print(
            f"{path.name}:{line}: 最上層的 `{name}` 和 {first_path.name}:{first_line} 同名（都在 {path.resolve().parent.name}/）。"
            f"同一類 script 共用一個 scope，名稱會互相衝突或蓋掉。加上這個檔案自己的前綴。"
        )
    if shared:
        print(f"\n共 {len(shared)} 個跨檔案同名的最上層宣告。")
    if exit_failures:
        print(f"\n共 {exit_failures} 個在 try 裡結束事件的呼叫（cancel／success／exit 會丟 EventExit）。")
    if loop_failures:
        print(f"\n共 {loop_failures} 個迴圈裡的 const（規則見 docs/collaboration/VERIFIED_FORMATS.md 的 Rhino 段落）。")
    if math_failures:
        print(f"\n共 {math_failures} 個 Rhino 沒有的 Math 常數（清單見本 script 的 UNDEFINED_MATH_CONSTANTS）。")
    if method_failures:
        print(f"\n共 {method_failures} 個 KubeJS 叫不到的原版方法呼叫（清單見本 script 的 UNMAPPED_METHODS）。")
    if failures:
        print(f"\n共 {failures} 個 Rhino 區塊宣告問題（規則見 docs/collaboration/VERIFIED_FORMATS.md 的 Rhino 段落）。")
    if failures or method_failures or exit_failures or math_failures or loop_failures or shared:
        return 1
    print("KubeJS Rhino 區塊宣告、迴圈 const、原版方法、EventExit、Math 常數與跨檔案同名檢查通過。")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
