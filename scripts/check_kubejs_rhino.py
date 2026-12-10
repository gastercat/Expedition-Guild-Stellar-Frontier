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

做法：不用 JS parser，自己切 token（跳過字串、樣板字串、註解與 regex），
再用大括號堆疊判斷每個 `{` 是函式本體、控制區塊還是物件字面量。

修法：把 `const`／`let` 移到函式最外層，或把那段邏輯抽到不含箭頭函式的一般 `function`。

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
    __slots__ = ("has_arrow", "line")

    def __init__(self, line):
        # 只看函式「裡面」有沒有箭頭函式；箭頭函式本身不算（探針：沒有內層箭頭的箭頭函式正常）。
        self.has_arrow = False
        self.line = line


def check_source(src):
    """回傳違規清單：(行號, 變數名, 函式開始行號；0 代表檔案最外層)。"""
    tokens = tokenize(src)
    # 大括號堆疊：('func', Func) / ('block', None) / ('object', None)；
    # 最底層是代表檔案最外層的假函式（最外層的區塊 const 在載入時就會爆）。
    braces = [("func", Func(0))]
    # 小括號堆疊：記錄 `(` 前面的 token，用來判斷 `) {` 是控制區塊還是函式本體。
    parens = []
    # 剛關掉的 `)` 前面是什麼。
    last_paren_opener = None
    candidates = []  # (Func, line, name)

    def enclosing_funcs():
        return [b[1] for b in braces if b[0] == "func"]

    for idx, tok in enumerate(tokens):
        prev = tokens[idx - 1] if idx > 0 else None
        v = tok.value

        if tok.kind == "punct" and v == "(":
            parens.append(prev.value if prev is not None else None)
            continue
        if tok.kind == "punct" and v == ")":
            last_paren_opener = parens.pop() if parens else None
            continue

        if tok.kind == "punct" and v == "=>":
            # 所有外層函式都算「含箭頭函式」。有大括號的箭頭函式本體在下一個 `{` 建立；
            # 沒有大括號的箭頭函式（`x => expr`）裡不可能有 const，不用另外追蹤。
            for f in enclosing_funcs():
                f.has_arrow = True
            continue

        if tok.kind == "punct" and v == "{":
            kind = "object"
            if prev is None or prev.value in (";", "{", "}"):
                kind = "block"
            elif prev.value == "=>":
                kind = "func"
            elif prev.value == ")":
                if last_paren_opener in TRANSPARENT_PAREN_KEYWORDS:
                    kind = "object"
                elif last_paren_opener in CONTROL_PAREN_KEYWORDS:
                    kind = "block"
                else:
                    kind = "func"
            elif prev.kind == "ident" and prev.value in CONTROL_BARE_KEYWORDS:
                kind = "block"
            elif prev.value == ":" and _after_case_label(tokens, idx - 1):
                kind = "block"  # switch 的 `case x: { ... }`
            elif prev.kind == "ident" and prev.value not in REGEX_PRECEDING_KEYWORDS:
                # `class X {`、`X extends Y {` 之類，或標籤後的區塊。當作不透明的區塊處理。
                kind = "object" if idx >= 2 and tokens[idx - 2].value in ("class", "extends") else "block"
            if kind == "func":
                braces.append(("func", Func(tok.line)))
            else:
                braces.append((kind, None))
            continue

        if tok.kind == "punct" and v == "}":
            if len(braces) > 1:
                braces.pop()
            continue

        if tok.kind == "ident" and v == "const":
            nxt = tokens[idx + 1] if idx + 1 < len(tokens) else None
            if nxt is None:
                continue
            name = nxt.value if nxt.kind == "ident" else "{…}" if nxt.value == "{" else "[…]"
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

    return [
        (line, name, func.line)
        for func, line, name in candidates
        if func.has_arrow
    ]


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
    for path in iter_files(argv[1:]):
        src = path.read_text(encoding="utf-8")
        try:
            rel = path.resolve().relative_to(ROOT)
        except ValueError:
            rel = path
        for line, name, func_line in check_source(src):
            failures += 1
            where = "檔案最外層" if func_line == 0 else f"從第 {func_line} 行開始的函式"
            print(
                f"{rel}:{line}: 區塊裡的 `const {name}`，所在的{where}含有箭頭函式，"
                f"Rhino 會丟 redeclaration of var。把它移到函式最外層，"
                f"或把這段邏輯抽到不含箭頭函式的一般 function。"
            )
    if failures:
        print(f"\n共 {failures} 個 Rhino 區塊宣告問題（規則見 docs/collaboration/VERIFIED_FORMATS.md 的 Rhino 段落）。")
        return 1
    print("KubeJS Rhino 區塊宣告檢查通過。")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
