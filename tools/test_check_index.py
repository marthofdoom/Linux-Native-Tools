#!/usr/bin/env python3
"""Test of check_index.py: a clean small repository passes, and one planted fault of every kind is caught.

The planted private strings are put together from parts, so that this file does not trip the check itself.
usage: test_check_index.py
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_index

CLEAN = {
    'README.md': '# Index\n\n[page](page.md#a-b--c) [again](page.md#twice-1) [tool](tools/t.py) [x](tools/x/README.md) [sub](sub/README.md) [web](https://example.com/a#b)\n',
    'page.md': '# A `b` / C!\n\n## Twice\n\n## Twice\n\n[back](README.md)\n\n```\n[not a link](nowhere.md)\n# not a heading\n```\n'
               'Fine: <deck-host>, ~/Games, /home/<user>/x, 127.0.0.1, SDK 10.0.26100.0, git@github.com, appid <appid>, app id 489830.\n'
               'Fine: <user>@<deck-host>, deck@<deck-host>, <instance>/root/x, C:\\Users\\<user>, C:\\users\\steamuser, ~/Games/<list>, ~/Games/umu/<appid>, settings.local.json.\n'
               'Fine: ::1, 2001:db8::1, RE::Actor, BSString::Add, 12:34:56, 00:11:22:33:44:55, app id of Skyrim is 489830, app id of form 0001FD77.\n',
    'tools/t.py': 'print(1)\n', 'tools/x/README.md': '# x\n', 'tools/x/x.py': '\n',
    'sub/README.md': '# Sub\n\n[inner](inner.md)\n', 'sub/inner.md': '# Inner\n',
}
FAULTS = [   # name, file, text to append (or None: new file), what the report must contain
    ('page nobody links', 'orphan.md', '# Orphan\n', 'UNLINKED     orphan.md'),
    ('page missing in a folder index', 'sub/orphan.md', '# Orphan\n', 'UNLINKED     sub/orphan.md: not linked from sub/README.md'),
    ('tool nobody links', 'tools/u.py', '\n', 'UNLINKED     tools/u.py'),
    ('tool folder without a page', 'tools/y/y.py', '\n', 'UNLINKED     tools/y/'),
    ('dead link', 'page.md', '[a](gone.md)\n', 'DEAD LINK    page.md'),
    ('link out of the repository', 'page.md', '[a](../other/a.md)\n', 'leaves the repository'),
    ('dead anchor in another page', 'README.md', '[a](page.md#gone)\n', 'DEAD ANCHOR  README.md'),
    ('dead anchor in the same page', 'page.md', '[a](#gone)\n', 'DEAD ANCHOR  page.md'),
    ('private mount', 'tools/t.py', '# /mn' + 't/disk/x\n', 'private path'),
    ('private home folder', 'page.md', '/hom' + 'e/somebody/x\n', 'private path'),
    ('address 192.168', 'page.md', '192.' + '168.1.20\n', 'private address'),
    ('address 10', 'page.md', 'ssh 10.' + '0.0.7\n', 'private address'),
    ('address 172', 'page.md', '172.' + '20.0.7\n', 'private address'),
    ('address of a tailnet', 'page.md', '100.' + '101.4.5\n', 'private address'),
    ('email', 'page.md', 'somebody' + '@' + 'mail.org\n', 'email'),
    ('app id', 'page.md', 'app' + 'id 3123' + '456789\n', 'app id'),
    ('app id in a prefix path', 'page.md', 'compat' + 'data/3123456789/pfx\n', 'app id'),
    ('app id in a Windows prefix path', 'page.md', 'compat' + 'data\\3123456789\n', 'app id'),
    ('app id of a shortcut', 'page.md', 'app' + ' id of the shortcut is 3123456789\n', 'app id'),
    ('user at the Deck', 'page.md', 'ssh de' + 'ck@steam' + 'deck\n', 'private host'),
    ('lan host', 'page.md', 'ssh mybox' + '.lan\n', 'private host'),
    ('mDNS host', 'page.md', 'ssh mybox' + '.local\n', 'private host'),
    ('mount seen from Wine', 'page.md', 'Z:' + '\\mnt\\disk\n', 'private path'),
    ('Windows home folder', 'page.md', 'C:' + '\\Users\\somebody\n', 'private path'),
    ('removable media', 'page.md', '/run/' + 'media/somebody/x\n', 'private path'),
    ('root home folder', 'page.md', 'cat /ro' + 'ot/x\n', 'private path'),
    ('a named folder in Games', 'page.md', '~/Ga' + 'mes/mylist/x\n', 'private path'),
    ('IPv6', 'page.md', 'fd12' + ':3456::7\n', 'private address'),
    ('IPv6 link local', 'page.md', 'fe80' + '::1\n', 'private address'),
    ('GitHub token', 'page.md', 'gh' + 'p_' + 'a1' * 18 + '\n', 'token'),
    ('private key', 'page.md', '-' * 5 + 'BEGIN OPENSSH PRIVATE ' + 'KEY' + '-' * 5 + '\n', 'private key'),
    ('pickle cache', 'tools/x/c.pkl', 'x\n', 'banned file type'),
    ('binary table', 'tools/x/v.bin', 'x\n', 'banned file type'),
]


def run(files):
    with tempfile.TemporaryDirectory() as d:
        for name, text in files.items():
            p = os.path.join(d, name); os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w') as f: f.write(text)
        return check_index.check(d)


def main():
    failed = 0
    got = run(CLEAN)
    if got: failed += 1
    print('FAIL clean repository reported: %s' % got if got else 'ok   clean repository passes')
    for name, path, text, want in FAULTS:
        files = dict(CLEAN); files[path] = files.get(path, '') + text
        got = run(files)
        good = len(got) == 1 and want in got[0]
        failed += not good
        print('%s %s%s' % ('ok  ' if good else 'FAIL', name, '' if good else ': wanted one line with %r, got %s' % (want, got)))
    print('%d failed' % failed)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
