#!/usr/bin/env python3
"""check_index.py -- keeps this repository findable and public-safe. Run it before every commit; CI runs it on every push.

Fails (exit 1, one line per problem) when
  UNLINKED   a page or a tool is not linked from the README.md that is responsible for it
  DEAD LINK  a relative link points to a file that does not exist, or outside the repository
  DEAD ANCHOR  a link names a heading that does not exist
  PRIVATE    a line holds a private path or host, a private network or IPv6 address, an email address, a Steam app id of a shortcut,
             a GitHub token or a private key header; or a file has a banned extension (binary caches, game files, saves, keys)
It finds some private data, not all of it: read the diff yourself.

Who is responsible: a folder with its own README.md indexes its own pages, and that README.md must be linked from above.
Everything else (pages in the root, handbook/, stubs/, loose files in tools/) is linked from the root README.md.

usage: check_index.py [repository]      Python 3 standard library only.
"""
import ipaddress, os, re, subprocess, sys

# Loopback addresses, documentation placeholders such as <deck-host> or /home/<user>, and public store ids are fine.
PUBLIC_APPIDS = {'489830', '1716740'}   # Skyrim Special Edition, Starfield
OCT = r'(?:25[0-5]|2[0-4]\d|1?\d?\d)'
PRIVATE = [
    ('private path', re.compile(r'(?<![\w.])/mn[t]/|(?<![\w.])/hom[e]/(?![<$*{.])\w|(?<![\w.])/run/medi[a]/(?![<$*{.])\w|(?<![\w.>}/-])/roo[t]/'
                                r'|(?:~|\$\{?HOME\}?)/Game[s]/(?![<$*{.]|umu\b)\w|\b[A-Z]:\\{1,2}(?:mn[t]|hom[e])\\'
                                r'|\b[A-Za-z]:[\\/]{1,2}User[s][\\/]{1,2}(?![<$%{*.]|Public\b|steamuser\b)\w')),
    ('private host', re.compile(r'(?<![\w.+-])(?:deck|root)@[A-Za-z0-9]|@steamdec[k]\b|\b[\w-]+\.(?:la[n]|home\.arpa)\b|\b[\w-]+\.loca[l](?![\w./(-])')),
    ('token', re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{40,})')),
    ('private key', re.compile(r'-{5}BEGIN [A-Z0-9 ]*PRIVATE KE[Y]')),
    ('private address', re.compile(r'(?<![\d.])(?:10\.%s|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.%s\.%s(?![\d.]*\d)' % (OCT, OCT, OCT))),
    ('email', re.compile(r'\b(?!git@)[\w.+-]+@(?!example\.)[\w-]+\.[A-Za-z]{2,}\b')),
    # Right after the words, four digits are enough; further off ("app id of the shortcut is N"), only a long number counts.
    ('app id', re.compile(r'(?:\bapp[ _-]?ids?\b(?:\W{0,4}|[^\d\n]{0,40}?\b(?=\d{8}))|\bcompatdata[\\/]{1,2}|\brungameid/)(\d{4,})', re.I)),
]
IPV6 = re.compile(r'(?<![\w:.])(?:[0-9A-Fa-f]{0,4}:){2,7}[0-9A-Fa-f]{0,4}(?![\w:])')
BANNED_EXT = ('.pkl', '.bin', '.exe', '.dll', '.ess', '.skse', '.esp', '.esm', '.esl', '.bsa', '.ba2', '.pem', '.key')
TOOL_EXT = ('.py', '.sh', '.java')
LINK = re.compile(r'!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)')
REFDEF = re.compile(r'^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)')


def repo_files(root):
    """Tracked files plus new ones that are not ignored; a plain walk outside git."""
    r = subprocess.run(['git', '-C', root, 'ls-files', '-co', '--exclude-standard', '-z'], capture_output=True, text=True)
    if r.returncode == 0:
        names = set(filter(None, r.stdout.split('\0')))
    else:
        names = {os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs}
    return sorted(n for n in names if os.path.isfile(os.path.join(root, n)))


def read(root, name):
    with open(os.path.join(root, name), 'rb') as f: data = f.read()
    if b'\0' in data[:4096]: return None      # binary
    return data.decode('utf-8', 'replace')


def prose(text):
    """(line number, line) outside fenced code blocks."""
    fence = None
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r'\s*(`{3,}|~{3,})', line)
        if fence:
            if m and m.group(1).startswith(fence): fence = None
            continue
        if m: fence = m.group(1); continue
        yield n, line


def anchors(text):
    """The anchors GitHub makes from the headings, plus explicit <a id> / <a name>."""
    out, seen = set(), {}
    for _, line in prose(text):
        out.update(re.findall(r'<a\s+(?:id|name)="([^"]+)"', line))
        m = re.match(r' {0,3}#{1,6}\s+(.*?)\s*#*\s*$', line)
        if not m: continue
        t = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', m.group(1)).lower()
        slug = re.sub(r'[^\w\- ]', '', t).replace(' ', '-')
        n = seen.get(slug, 0); seen[slug] = n + 1
        out.add('%s-%d' % (slug, n) if n else slug)
    return out


def links(text):
    for n, line in prose(text):
        line = re.sub(r'(`+)(?:(?!\1).)*\1', lambda m: '' if '](' in m.group(0) else m.group(0), line)
        for m in LINK.finditer(line): yield n, m.group(1)
        m = REFDEF.match(line)
        if m: yield n, m.group(1)


def index_of(name, files):
    """The README.md that has to link this file."""
    d = os.path.dirname(name)
    if os.path.basename(name) == 'README.md': d = os.path.dirname(d)
    while d:
        if d + '/README.md' in files: return d + '/README.md'
        d = os.path.dirname(d)
    return 'README.md'


def ipv6(line):
    """The first IPv6 address of a machine in the line, or None. Loopback, the documentation range and code such as A::B do not count."""
    for m in IPV6.finditer(line):
        s = m.group(0)
        try: a = ipaddress.IPv6Address(s)
        except ValueError: continue
        if a.is_loopback or a.is_unspecified or a in ipaddress.IPv6Network('2001:db8::/32'): continue
        if not re.search(r'\d', s): continue
        if len(list(filter(None, s.split(':')))) >= 3 or re.match(r'(?:fe80|f[cd][0-9a-f]{2}):', s, re.I): return s
    return None


def check(root):
    files = repo_files(root); fileset = set(files); problems = []
    dirs = {os.path.dirname(f) for f in files}; dirs |= {d[:i] for d in set(dirs) for i in range(len(d)) if d[i] == '/'}
    texts = {}
    for f in files:
        t = read(root, f)
        if t is not None: texts[f] = t
    if 'README.md' not in fileset: return ['UNLINKED     README.md: the index itself is missing']
    pages = {f: t for f, t in texts.items() if f.lower().endswith('.md')}
    anch = {f: anchors(t) for f, t in pages.items()}

    linked = {}                                     # page -> set of link targets
    for f, t in pages.items():
        linked[f] = set()
        for n, target in links(t):
            if re.match(r'[a-z][a-z0-9+.-]*:|//', target, re.I): continue
            path, _, frag = target.partition('#')
            path = path.replace('%20', ' ')
            dest = os.path.normpath(os.path.join(os.path.dirname(f), path)) if path else f
            if dest.startswith('..') or os.path.isabs(dest):
                problems.append('DEAD LINK    %s:%d: %s leaves the repository' % (f, n, target)); continue
            if dest not in fileset and dest not in dirs and dest != '.':
                problems.append('DEAD LINK    %s:%d: %s does not exist' % (f, n, target)); continue
            linked[f].add(dest)
            if frag and dest in anch and frag not in anch[dest]:
                problems.append('DEAD ANCHOR  %s:%d: %s has no heading for #%s' % (f, n, dest, frag))

    need = [f for f in pages if f != 'README.md']
    need += [f for f in files if os.path.dirname(f) == 'tools' and f.endswith(TOOL_EXT)]
    for f in need:
        idx = index_of(f, fileset)
        if f not in linked.get(idx, ()): problems.append('UNLINKED     %s: not linked from %s' % (f, idx))
    for d in sorted({'/'.join(f.split('/')[:2]) for f in files if f.startswith('tools/') and f.count('/') > 1}):
        if d + '/README.md' not in fileset: problems.append('UNLINKED     %s/: a tool folder needs a README.md' % d)

    for f in files:
        if f.lower().endswith(BANNED_EXT): problems.append('PRIVATE      %s: banned file type' % f)

    for f, t in texts.items():
        for n, line in enumerate(t.splitlines(), 1):
            a = ipv6(line)
            if a: problems.append('PRIVATE      %s:%d: private address: %s' % (f, n, a))
            for kind, rx in PRIVATE:
                for m in rx.finditer(line):
                    if kind == 'app id' and m.group(1) in PUBLIC_APPIDS: continue
                    problems.append('PRIVATE      %s:%d: %s: %s' % (f, n, kind, m.group(0))); break
    return problems


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    problems = check(root)
    for p in problems: print(p)
    print('check_index: %d problem(s)' % len(problems) if problems else 'check_index: OK')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
