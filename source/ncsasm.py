"""Tiny assembler for KOTOR's compiled script format (NCS), from the public format notes.

Written for the CC0 Endar Spire skip (Thomas, 2026-12-14), so we need no third-party
script compiler. Supports just what a void main() of engine calls needs:
  consts <text>      push a string constant
  consti <int>       push an int constant
  constf <float>     push a float constant
  action <id> <argc> call engine routine <id> with <argc> arguments from the stack
The program is wrapped the way the game's own scripts are: JSR to main, RETN, main..., RETN.

  python -I ncsasm.py out.ncs < program.txt
"""
import struct
import sys


def assemble(lines):
    body = bytearray()
    for raw in lines:
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        op, _, arg = line.partition(" ")
        if op == "consts":
            b = arg.strip('"').encode("latin-1") if arg.strip() != '""' else b""
            body += bytes([0x04, 0x05]) + struct.pack(">H", len(b)) + b
        elif op == "consti":
            body += bytes([0x04, 0x03]) + struct.pack(">i", int(arg))
        elif op == "constf":
            body += bytes([0x04, 0x04]) + struct.pack(">f", float(arg))
        elif op == "action":
            rid, argc = arg.split()
            body += bytes([0x05, 0x00]) + struct.pack(">HB", int(rid), int(argc))
        else:
            raise ValueError(f"unknown op {op!r}")
    body += bytes([0x20, 0x00])                       # RETN from main
    prog = bytes([0x1E, 0x00]) + struct.pack(">i", 8) + bytes([0x20, 0x00]) + bytes(body)
    total = 13 + len(prog)
    return b"NCS V1.0" + b"B" + struct.pack(">I", total) + prog


if __name__ == "__main__":
    data = assemble(sys.stdin.read().splitlines())
    open(sys.argv[1], "wb").write(data)
    print(len(data), "bytes")
