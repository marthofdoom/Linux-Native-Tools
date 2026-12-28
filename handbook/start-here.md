# Start here

One page: how to find what is known, what to read before you research, and how to write down what you found. For people and for any AI.

## Find it

1. The [index](../README.md) lists every page **by task and by symptom**. One step should be enough.
2. Not there? Search the repository for the exact name, id or address (`git grep -n 38048`).
3. Look into [dead-ends.md](../dead-ends.md): somebody may have tried it.

| You are about to | Read first |
|---|---|
| fix a bug or research anything | [how-to-think.md](how-to-think.md) |
| change code, review, or hand work to somebody | [how-to-work.md](how-to-work.md) |
| design something that touches the engine | [engine-thinking.md](engine-thinking.md) |
| ask "how does the engine do X" | the engine page in the index, then [research-method.md](../research-method.md) |
| use or add an address, a hook or a signature | [hook-site-verification.md](../hook-site-verification.md), then the known hooks in the index |
| build, install or release | the "Build and ship" part of the index |

## Before an engine question

- **Which game version?** 1.5.97, 1.6.1170, 1.6.1179 (GOG), 1.7.104 or Starfield. A fact for one is only a lead for another.
- **What trust word does the fact carry?** Below. READ means that nobody saw it run.
- **Verify, don't derive again.** Check the address against your exe. That takes minutes; finding it again takes days.
- If your result contradicts a page, one of the two is wrong. Find out which, and correct the page in the same piece of work.

## The four trust words

| Word | Means |
|---|---|
| **PROVEN** | seen running: a log line, a test or an observed effect |
| **SHIPPED** | in the code of a published release, for a game version it supports, in use by thousands of players without a report against that address, offset or layout |
| **READ** | from the disassembly, source or a record dump; not in a release, or not for that version |
| **CLAIMED** | only stated |

**SHIPPED says that an address is right and safe to use. It does not say how the engine behaves, nor that a hook ever fires, and it counts only for the game
versions it names.** The full rule is in [how-to-work.md](how-to-work.md#the-four-trust-words).

## How to record a finding

What counts: whatever another mod, or the same one in a year, would need. Engine behavior, addresses, layouts, file formats, traps, methods, tools, and
**dead ends**. What does not: a project's design, its tuning values, its plans.

Put it on the page where somebody would look for it, in this form:

```
### <short factual title>
<Game versions>. <PROVEN | SHIPPED | READ | CLAIMED>, <by what: log, test, disassembly, release of which mod>. <Source: repository and file or commit.>
<The finding, complete enough to be used without the source. A table where there are many addresses.>
```

Rules:

1. **One trust word per statement.** If the address is SHIPPED and the behavior is READ, say both.
2. **Every address with its game version.** Id and RVA, and the expected bytes at a call site.
3. **Corrections replace the old text.** Say in one sentence what was wrong and what disproved it, so nobody brings it back.
4. **Dead ends too:** what was tried, what disproved it. One line in [dead-ends.md](../dead-ends.md) with a link.
5. **Not sure is a finding.** Two sources that disagree are written down with both and which is newer.
6. **The repository is public.** No private paths, host names, people, saves or app ids. No game files, no Address Library files, no code or disassembly of
   other authors. Facts about their mods are fine; nothing copied from GPL code.
7. **A new page is linked from the [index](../README.md)** under the question it answers, in the same commit. A fact counts as recorded only when it is on `main`
   and linked: finished pages have been overlooked because they sat on a branch or in no index.
8. Run `python3 tools/check_index.py` before you commit. It finds unlinked pages, dead links and some private data; read the
   diff yourself.

Write American English in plain words. Use the same word for the same thing on every page.
