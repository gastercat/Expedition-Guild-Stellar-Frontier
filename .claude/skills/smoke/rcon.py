#!/usr/bin/env python3
"""Send one command to a local Minecraft server over RCON and print the reply.

Usage:
    python3 -I rcon.py <work_dir> <command...>

The port and password are read from <work_dir>/server.properties, which the
/smoke skill writes for each session, so nothing secret goes on the command
line or into the repo. Only connects to 127.0.0.1.

Protocol (Source RCON, as used by Minecraft): each packet is
<int32 length><int32 request id><int32 type><ascii body>\\0\\0, little endian.
Type 3 = login, 2 = command, 0 = response. A failed login answers with id -1.
"""

import socket
import struct
import sys
from pathlib import Path

LOGIN, COMMAND = 3, 2

# Commands Claude may send without asking, matched on the first word.
# Not listed on purpose: execute (wraps any other command, so it would bypass
# this list), deop/ban/pardon/whitelist/kick (player management), save-off,
# setblock/fill/clone (world editing beyond what a test needs).
ALLOWED_COMMANDS = {
    # read-only
    "list", "locate", "seed", "tps", "forge",
    # pack systems under test
    "gamestage", "ftbquests", "invasion", "kubejs", "reload",
    # moving the test along
    "give", "effect", "time", "weather", "gamemode", "tp", "teleport",
    "summon", "kill", "xp", "experience", "attribute",
    # Yoi asked for these (2026-12-07): no time to type them mid-fight
    "enchant", "difficulty",
    # keeps a test area ticking; without a player online the server stops
    # updating entities after 300 ticks (/transforming-weapon section 12)
    "forceload",
    # server control: op is needed once so Yoi can type commands, and the
    # server only listens on 127.0.0.1 (see SKILL.md step 3)
    "op", "say", "stop",
}


def is_allowed(command: str) -> bool:
    """Return True if Claude may send this command to the test server.

    `command` has no leading slash, e.g. "gamestage add Yoi eg.class.gunner".
    """
    words = command.split()
    if not words:
        return False
    name = words[0].lower()
    if name in ALLOWED_COMMANDS:
        return True
    # `data` can also rewrite NBT; only reading is allowed.
    return name == "data" and len(words) > 1 and words[1] == "get"


def read_properties(work_dir: Path) -> dict:
    props = {}
    for line in (work_dir / "server.properties").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            props[key.strip()] = value.strip()
    return props


def send(sock: socket.socket, request_id: int, kind: int, body: str) -> None:
    payload = struct.pack("<ii", request_id, kind) + body.encode("utf-8") + b"\0\0"
    sock.sendall(struct.pack("<i", len(payload)) + payload)


def receive(sock: socket.socket) -> tuple[int, str]:
    def exact(n: int) -> bytes:
        data = b""
        while len(data) < n:
            chunk = sock.recv(n - len(data))
            if not chunk:
                raise ConnectionError("server closed the RCON connection")
            data += chunk
        return data

    (length,) = struct.unpack("<i", exact(4))
    request_id, _kind = struct.unpack("<ii", exact(8))
    body = exact(length - 8)[:-2].decode("utf-8", errors="replace")
    return request_id, body


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    work_dir = Path(sys.argv[1])
    command = " ".join(sys.argv[2:]).lstrip("/")

    if not is_allowed(command):
        print(f"refused: '{command}' is not on the allowlist; ask Yoi first", file=sys.stderr)
        return 3

    props = read_properties(work_dir)
    if props.get("enable-rcon") != "true":
        print("RCON is not enabled in server.properties", file=sys.stderr)
        return 1

    with socket.create_connection(("127.0.0.1", int(props["rcon.port"])), timeout=10) as sock:
        send(sock, 1, LOGIN, props["rcon.password"])
        if receive(sock)[0] == -1:
            print("RCON login failed", file=sys.stderr)
            return 1
        send(sock, 2, COMMAND, command)
        _, reply = receive(sock)
    print(reply)
    return 0


if __name__ == "__main__":
    sys.exit(main())
