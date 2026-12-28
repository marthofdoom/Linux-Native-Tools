#!/usr/bin/env python3
"""Build the website from the Markdown pages. The menu comes from README.md, so a page linked there is on the site.

    pip install markdown-it-py
    python3 tools/build_site.py OUT_DIR      # OUT_DIR must be new or empty

Fails when a link inside the site leads nowhere. Needs no network; the pages load nothing from other sites.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote

from markdown_it import MarkdownIt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = 'https://github.com/marthofdoom/Linux-Native-Tools'
NAME = 'Linux-Native-Tools'
TRUST = {'PROVEN': 'seen running', 'SHIPPED': 'in a released mod, used by thousands without a report',
         'READ': 'from the disassembly or source, not seen running', 'CLAIMED': 'only stated'}
WORD = re.compile(r'\b(%s)\b' % '|'.join(TRUST))


def out_name(page):
    folder, base = os.path.split(page)
    return os.path.join(folder, 'index.html' if base == 'README.md' else base[:-3] + '.html')


def slug(text, seen):
    """The anchor GitHub makes from a heading (same rule as check_index.py)."""
    text = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', text).lower()
    text = re.sub(r'[^\w\- ]', '', text).replace(' ', '-')
    n = seen.get(text, 0)
    seen[text] = n + 1
    return '%s-%d' % (text, n) if n else text


def plain(token):
    return ''.join(' ' if c.type in ('softbreak', 'hardbreak') else c.content for c in token.children or []
                   if c.type in ('text', 'code_inline', 'softbreak', 'hardbreak'))


class Site:
    def __init__(self, files):
        self.files = set(files)
        self.pages = sorted(f for f in files if f.endswith('.md'))
        self.md = MarkdownIt('commonmark', {'html': True}).enable(['table', 'strikethrough'])
        self.tokens, self.titles, self.ids, self.wanted, self.errors = {}, {}, {}, [], []
        for page in self.pages:
            with open(os.path.join(ROOT, page), encoding='utf-8') as f:
                self.tokens[page] = self.md.parse(f.read())
            self.name_headings(page)

    def name_headings(self, page):
        seen, ids = {}, set()
        tokens = self.tokens[page]
        for i, t in enumerate(tokens):
            if t.type == 'heading_open':
                name = slug(tokens[i + 1].content, seen)
                t.attrSet('id', name)
                ids.add(name)
                if t.tag == 'h1':
                    self.titles.setdefault(page, plain(tokens[i + 1]))
            for c in (t.children or []) + [t]:
                if c.type == 'image' and not re.match(r'https?:', c.attrGet('src')):
                    self.errors.append('%s: %s: pictures from this repository are not supported yet' % (page, c.attrGet('src')))
                if c.type in ('html_inline', 'html_block'):
                    if re.search(r'<\s*(script|iframe|object|embed|style|img|a\s[^>]*href)|\son\w+\s*=|javascript:', c.content, re.I):
                        self.errors.append('%s: raw HTML that is not allowed: %s' % (page, c.content.strip()[:60]))
                    ids.update(re.findall(r'<a\s+(?:id|name)="([^"]+)"', c.content))
        self.titles.setdefault(page, page)
        self.ids[page] = ids

    def link(self, page, href):
        """The address on the site for a link as it stands in a Markdown page."""
        if re.match(r'[a-z][a-z0-9+.-]*:|//', href):
            return href
        path, _, anchor = unquote(href).partition('#')
        target = os.path.normpath(os.path.join(os.path.dirname(page), path)) if path else page
        if target not in self.files and target + '/README.md' in self.files:
            target += '/README.md'
        if target in self.tokens:
            self.wanted.append((page, href, target, anchor))
            there = os.path.relpath(out_name(target), os.path.dirname(out_name(page)) or '.')
            return there + ('#' + anchor if anchor else '')
        if target in self.files:
            return '%s/blob/main/%s' % (REPO, target)
        if any(f.startswith(target + '/') for f in self.files):
            return '%s/tree/main/%s' % (REPO, target)
        self.errors.append('%s: %s leads nowhere' % (page, href))
        return href

    def name_link(self, page, link, children):
        """A link that shows only a file name shows the page's title instead."""
        text = children[children.index(link) + 1]
        path = link.attrGet('href').partition('#')[0]
        target = os.path.normpath(os.path.join(os.path.dirname(page), path))
        if target in self.titles and text.type in ('text', 'code_inline') and text.content in (path, os.path.basename(path), target):
            text.type, text.tag, text.content = 'text', '', self.titles[target].partition(':')[0]

    def body(self, page):
        tokens = self.tokens[page]
        for i, t in enumerate(tokens):
            in_heading = i and tokens[i - 1].type == 'heading_open'
            depth = 0
            for c in t.children or []:
                if c.type == 'link_open':
                    depth += 1
                    self.name_link(page, c, t.children)
                    c.attrSet('href', self.link(page, c.attrGet('href')))
                elif c.type == 'link_close':
                    depth -= 1
                elif c.type == 'text' and not depth and not in_heading and WORD.search(c.content):
                    c.type = 'html_inline'
                    c.content = WORD.sub(lambda m: '<span class="t %s" title="%s">%s</span>'
                                         % (m.group(1).lower(), TRUST[m.group(1)], m.group(1)), html.escape(c.content, quote=False))
        text = self.md.renderer.render(tokens, self.md.options, {})
        text = text.replace('<table>', '<div class="wide"><table>').replace('</table>', '</table></div>')
        return re.sub(r'(<h([23]) id="([^"]+)">)(.*?)(</h\2>)', r'\1\4<a class="here" href="#\3" aria-label="Link to this section">#</a>\5', text)

    def menu(self):
        """[(group, [(page, label)])] in the order of README.md, then the pages of each folder that has its own index."""
        groups, used = [], {'README.md'}
        tokens = self.tokens['README.md']
        for i, t in enumerate(tokens):
            if t.type == 'heading_open' and t.tag in ('h2', 'h3'):
                groups.append((plain(tokens[i + 1]).partition(', first')[0], []))
            children = t.children or []
            for k, c in enumerate(children):
                if c.type != 'link_open' or not groups:
                    continue
                target = os.path.normpath(c.attrGet('href').partition('#')[0])
                if target in self.tokens and target not in used:
                    used.add(target)
                    end = next(n for n in range(k, len(children)) if children[n].type == 'link_close')
                    label = ''.join(x.content for x in children[k:end] if x.type in ('text', 'code_inline'))
                    groups[-1][1].append((target, 'Overview' if label.endswith('README.md') else label[:1].upper() + label[1:]))
        for group, entries in groups:
            for target, _ in list(entries):
                folder = os.path.dirname(target)
                if os.path.basename(target) == 'README.md' and folder and '/' not in folder:
                    for page in self.pages:
                        if page.startswith(folder + '/') and page not in used:
                            used.add(page)
                            entries.append((page, self.titles[page].partition(':')[0]))
        rest = [(p, self.titles[p]) for p in self.pages if p not in used]
        if rest:
            groups.append(('More', rest))
        return [g for g in groups if g[1]]

    def search_entries(self, page):
        """One entry per section: [title, anchor, text]."""
        out, row = [[self.titles[page], '', []]], None
        tokens = self.tokens[page]
        for i, t in enumerate(tokens):
            if t.type == 'heading_open' and t.tag != 'h1':
                out.append([plain(tokens[i + 1]), t.attrGet('id'), []])
            elif t.type == 'tr_open':
                row = []
            elif t.type == 'tr_close':
                out[-1][2].append(' | '.join(row))
                row = None
            elif t.type in ('inline', 'fence', 'code_block') and not (i and tokens[i - 1].type == 'heading_open'):
                (out[-1][2] if row is None else row).append(plain(t) if t.type == 'inline' else t.content)
        return [[a, b, re.sub(r'[ \t]+', ' ', '\n'.join(c)).strip()] for a, b, c in out]


def page_html(site, page, menu, template):
    here = os.path.dirname(out_name(page)) or '.'
    up = os.path.relpath('.', here)
    parts = []
    for group, entries in menu:
        inside = any(p == page for p, _ in entries)
        items = ''.join('<li><a href="%s"%s>%s</a></li>' % (html.escape(os.path.relpath(out_name(p), here)),
                        ' aria-current="page"' if p == page else '', html.escape(label)) for p, label in entries)
        parts.append('<details%s><summary>%s</summary><ul>%s</ul></details>' % (' open' if inside else '', html.escape(group), items))
    title = site.titles[page]
    values = {'TITLE': html.escape(title if page == 'README.md' else '%s - %s' % (title, NAME)), 'UP': up, 'MENU': ''.join(parts),
              'BODY': site.body(page), 'SOURCE': '%s/blob/main/%s' % (REPO, page), 'REPO': REPO, 'NAME': NAME,
              'KIND': 'home' if page == 'README.md' else 'page'}
    return re.sub(r'\{\{(\w+)\}\}', lambda m: values[m.group(1)], template)


def build(out):
    if os.path.isdir(out) and os.listdir(out):
        raise SystemExit('%s is not empty' % out)
    listed = subprocess.run(['git', '-C', ROOT, 'ls-files', '-z', '--cached', '--others', '--exclude-standard'], check=True, capture_output=True, text=True)
    site = Site([f for f in listed.stdout.split('\0') if f and os.path.exists(os.path.join(ROOT, f))])
    with open(os.path.join(ROOT, 'tools/site/page.html'), encoding='utf-8') as f:
        template = f.read()
    menu, search = site.menu(), []
    for page in site.pages:                       # before body(), which rewrites the tokens
        search.append([out_name(page), site.titles[page], site.search_entries(page)])
    for page in site.pages:
        target = os.path.join(out, out_name(page))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, 'w', encoding='utf-8') as f:
            f.write(page_html(site, page, menu, template))
    for page, href, target, anchor in site.wanted:
        if anchor and anchor not in site.ids[target]:
            site.errors.append('%s: %s has no such section' % (page, href))
    with open(os.path.join(out, 'search.json'), 'w', encoding='utf-8') as f:
        json.dump(search, f, ensure_ascii=False, separators=(',', ':'))
    for name in ('style.css', 'site.js'):
        shutil.copy(os.path.join(ROOT, 'tools/site', name), out)
    for e in site.errors:
        print('ERROR', e)
    print('%d pages, %d menu groups, %d problem(s)' % (len(site.pages), len(menu), len(site.errors)))
    return 1 if site.errors else 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(build(sys.argv[1]))
