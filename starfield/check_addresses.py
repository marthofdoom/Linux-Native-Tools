#!/usr/bin/env python3
"""Compare the tables in address-table-1.16.244.md with a Starfield.exe and its Address Library file.

    python3 check_addresses.py <Starfield.exe> <versionlib-*.bin> [address-table.md]

Reads only. Standard library only. Exit code 0 = no row is bad, 1 = at least one is.
With the library of 1.16.244.0 every row must match: the id resolves to the written RVA, the first
bytes are the same (an E8 call with its distance), the function named in "Calls" has the written RVA
and the call reaches it. A newer exe with its own library file is compared more loosely: addresses
are expected to move, so the output lists the rows that moved (the id still resolves, the code is the
same) apart from those that changed, and an exit code 0 does not mean that the written RVAs still
hold. A changed row must be read again; never just take over the new number.
A table line that starts with "| 0x" and cannot be read, or a number of rows other than the expected
one, is bad with every library.
"""
import os
import re
import struct
import sys

ROW = re.compile(r'\| 0x([0-9A-F]+) \| (\d+)(?: \+0x([0-9A-F]+))? \| (?:`([0-9A-F ]+)`)? ?'
                 r'\| (?:0x([0-9A-F]+) \((\d+)\))? ?\|')
TABLE_VERSION = (1, 16, 244, 0)
TABLE_ROWS = 613  # change it together with the table


def library(path):
    with open(path, 'rb') as f:
        b = f.read()
    count, = struct.unpack_from('<I', b, 0x5C)
    if struct.unpack_from('<I', b, 0)[0] != 5 or len(b) != 96 + 4 * count:
        sys.exit(f'{path}: not a format 5 Address Library file')
    return struct.unpack_from('<4I', b, 4), struct.unpack_from(f'<{count}I', b, 96)


class Exe:
    def __init__(self, path):
        with open(path, 'rb') as f:
            self.b = f.read()
        pe, = struct.unpack_from('<I', self.b, 0x3C)
        count, = struct.unpack_from('<H', self.b, pe + 6)
        first = pe + 24 + struct.unpack_from('<H', self.b, pe + 20)[0]
        self.sections = [struct.unpack_from('<8x4I', self.b, first + 40 * i) for i in range(count)]

    def read(self, rva, size):
        for vsize, start, rawsize, raw in self.sections:
            if start <= rva and rva + size <= start + min(vsize, rawsize):
                return self.b[raw + rva - start:raw + rva - start + size]
        return b''


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    exe = Exe(sys.argv[1])
    version, rva = library(sys.argv[2])
    here = os.path.dirname(os.path.abspath(__file__))
    table = sys.argv[3] if len(sys.argv) == 4 else os.path.join(here, 'address-table-1.16.244.md')
    print('library for game version', '.'.join(map(str, version)))
    exact = version == TABLE_VERSION
    if not exact:
        print('WARNING: not the game version of the table (%s). Moved addresses are expected;'
              % '.'.join(map(str, TABLE_VERSION)))
        print('WARNING: do NOT use the written RVAs with this version, whatever the exit code says.')

    def address(ident, offset=0):
        base = rva[ident] if ident < len(rva) else 0
        return base + offset if base else 0

    rows = moved = 0
    bad = []
    with open(table, encoding='ascii') as f:
        for number, line in enumerate(f, 1):
            m = ROW.match(line)
            if not m:
                if line.startswith('| 0x'):
                    bad.append((line.split('|')[1].strip(), 'the row cannot be read', f'line {number}'))
                continue
            rows += 1
            written = int(m[1], 16)
            now = address(int(m[2]), int(m[3] or '0', 16))
            name = line.split('|')[5].strip()
            if not now:
                bad.append(('0x' + m[1], 'the id does not exist in this version', name))
                continue
            if now != written:
                moved += 1
                if exact:
                    bad.append(('0x' + m[1], 'the id resolves to 0x%X' % now, name))
                    continue
                print('MOVED  0x%s -> 0x%X  (%s)' % (m[1], now, name))
            if exact and m[5] and int(m[5], 16) != address(int(m[6])):
                bad.append(('0x' + m[1], 'the written call target 0x%s is not id %s' % (m[5], m[6]), name))
                continue
            if m[4]:
                want = bytes.fromhex(m[4])
                got = exe.read(now, len(want))
                call = m[5] and want[0] == 0xE8
                # a call's distance changes when code moves: with another version compare its target only
                if (exact or not call) and got != want:
                    bad.append(('0x' + m[1], 'other bytes: ' + got.hex(' ').upper(), name))
                elif call:
                    target = now + 5 + struct.unpack('<i', got[1:5])[0] if got[:1] == b'\xE8' else 0
                    if not target or target != address(int(m[6])):
                        bad.append(('0x' + m[1], 'the call goes elsewhere', name))
    if rows != TABLE_ROWS:
        bad.append(('-', f'{rows} rows were read, {TABLE_ROWS} are expected', 'whole table'))
    for item in bad:
        print('BAD  %s  %s  (%s)' % item)
    print(f'{rows} rows, {len(bad)} faults, {moved} at another address than written')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
