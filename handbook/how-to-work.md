# How to work

These rules are for anybody who changes a mod, person or AI. "These are what every one of those learned the hard way, in common."
How to find a cause is in [how-to-think.md](how-to-think.md). A project's own `CLAUDE.md` decides what its code does; its game and
feature rules win. This page is how you work with the code.

## Scope

- **Do exactly what the brief asks, nothing else.** No refactors, moves, splits, or "while I was in there" fixes. If the work looks like
  it needs one, stop and report it. This is stronger than any "keep it small" rule: a mechanical move is exactly the change whose
  breakage shows up in the field.
- **Before you change X, know what depends on X.**
- Stay inside the files you were given. Touching another one, even something obviously related, is reported, not assumed.
- Don't create branches, tags, releases or merges nobody asked for.
- Look before you overwrite or stop something you didn't make. If you didn't make it, ask.

## Read first, search first

- **Read the code before you change it.**
- Consult the project's map before touching anything, and [start-here.md](start-here.md) before researching an engine question.
- Search for the name, then read a small window around it. Never read a whole large file cold. Never search `/` or a mount root.
- Line numbers in notes drift. Check a note against the present code before you rely on it, and correct the note when the code moved.

## Verify or refuse

- Check every address, offset, id and signature against the real thing; headers and notes can be wrong. If a check fails, stop with a
  clear message instead of picking another plausible value.
- Quote the interface from the source with file and line. "It would work" is not verification. Two red builds in one night came from
  two names that sounded right and did not exist.
- Don't invent a matching quote to make it fit. If the source does not say it, report that.
- **A limit that is only in prose is not a limit.** Check it in code, right before the action.

## Shape of the code

- **One concern, one file.** A new mechanism gets its own file.
- **Values in one named table with one reader,** not scattered through the code. Two readers of the same thing is how duplication is
  born: followers once hoarded loot because two functions judged the same item differently.
- Design with future tweaks in mind. A new kind of thing should be a table row or one function, and the project's map says where.
- **Don't stutter.** Collect state in small steps; size every timeout and budget from the real refresh cadence, not a guess.
- **Proper solutions, not workarounds.** Every workaround is a documented degrade; a fix is not. When a compromise can't be avoided,
  name it and write down why.

## Proof, not assertion

- **Prove against the real thing, not an assumption.** A green build proves a path *exists*; watching it run proves it *works*.
- **Never declare victory on someone else's green check.** Confirm that the latest verified run belongs to *your* change: compare the
  commit id of the run with yours. A canceled or pending run is not a result.
- **A new test must fail when you deliberately break the code.** Show that once, then undo the break.
- Real output goes into the report and the commit message. Not run = say so.
- The installed build is part of the proof. "The fix didn't work" is often "the old build was running": compare checksums.

### The four trust words

Every fact in this repository carries one of these words, the game version, and its source.

| Word | Means |
|---|---|
| **PROVEN** | seen running: a log line, a test or an observed effect |
| **SHIPPED** | in the code of a published release, for a game version that release supports, in use by thousands of players without a report against that address, offset or layout |
| **READ** | from the disassembly, the source or a record dump; not in a release, or not for that version |
| **CLAIMED** | only stated |

What SHIPPED covers: the address, offset, id or signature is right and safe to use. What it does **not** cover:

- **How the engine behaves.** That an address is right says nothing about what the engine does with it, or when.
- **That a hook ever fires.** A mod once deployed five correct hooks on a class the engine did not build in the next two sessions
  ([the case](engine-thinking.md#5-a-path-that-exists-may-never-run)). Such statements need PROVEN or stay READ.
- **Another game version.** Thousands of players on 1.6.1170 say nothing about a build few people use. There it stays READ unless a log
  shows it.
- **Anything outside the release:** a branch, a probe, a developer build.

Name the mod and the game version next to the word, for example "SHIPPED (MFO, 1.6.1170)". In this repository SHIPPED speaks for 1.6.1170: Skyrim 1.5.97 is READ unless marked PROVEN.

## Review

You are more likely to be wrong in the exact spot you set out to defend, so review for anomalies, not for confirmation.

- **Read the diff line by line, starting with the file list, for what you did not expect:** new files, deletions, moves, files outside
  the brief. Unexplained means stop. The case: a reviewer did run the file list, saw a new file of 461 lines, and approved, because he
  was looking for the three words he expected. A review that only confirms the story you arrived with is not a review.
- **A summary is not a review.** Neither is a green build: it proves that the code compiles, not that it does what was asked.
- **Whoever wrote it does not review it.** Give the reviewer the code, the brief and precise questions, not your conclusion.
- **Match the check to the change:**

| Change | Review |
|---|---|
| hooks, addresses, binary interfaces, save formats, threading, splitting files | full adversarial review, until nothing serious is left; never downgraded to a cheap read |
| logic inside an existing mechanism | one focused pass |
| comments, documents, strings | prove mechanically that no code changed ([how](../git-review-hygiene.md#comment-only-commits)) |

- **Severity:** SEV-1 crash or data loss, SEV-2 wrong behavior users meet, SEV-3 wrong in a real but limited case, SEV-4 and SEV-5 minor.
- **Reviews converge.** A round with nothing above SEV-3 ends the cycle. The rest is written to a backlog word for word, with the commit
  id, and drained in one later batch: never dropped, never derived again. Findings about save data, threading or binary interfaces, and
  ones the next test would hit, are fixed at once whatever their grade.

## When a test in the game surprises you

- Gather first: logs, the checksum of the installed build, the switches that were set, times. Attribute every line to its actor.
- **Then let somebody conclude who does not carry your theory.** From one eight-minute log, the person who had gathered it named four
  confident causes. A fresh reader with the same evidence overturned all four: one "leak" was by design, one spell belonged to an enemy,
  one value was read before it was written, one "wrong setting" was a bug in the code.
- Hand over the evidence and what it cannot show, not the suspicion.
- **Log volume is not importance.** A failing path that retries is loud by construction. Rank by what the player needs.
- Search for what is missing too. "Zero evictions, still broken" proved that a fault was in the save.

## Handing over

- **One agent, one branch, one working tree.** Commit work in progress at each coherent checkpoint, with the real output in the message.
- For anything over a few steps, keep a worklog on disk: what you checked, decided and why, what failed, what's next. Read it first when
  you pick up again. End it with a handoff: state, what remains, where.
- Whoever takes over gets the branch, the commit id, the end of the log and the list of findings. If a wrong premise caused a failure,
  say which old notes no longer count.
- **A brief answers eight things:** the goal and why; where (branch, commit, files); what to read, as file and section; what is settled
  and ruled out; what is tempting but not part of it; which checks must pass on the final commit; working rules (temporary files, limits
  of the machine, what must never become public); what the report must contain.
- **Name your uncertainty.** The one to five places you are least sure of, with file and line. Report failures and skipped steps
  plainly. "I am not sure" is a good answer.

## Write it down, here

A finding that stays in a project or a chat is lost, and gets researched twice. New engine facts, methods and dead ends go into this
repository in the same piece of work: [how to record a finding](start-here.md#how-to-record-a-finding).

## For helpers that act on a running game or system

This section is for programs that watch a state and act on it, such as a game helper or a service manager. It is not about coding.
Small pieces, each run and checked:

1. **Rules find a problem** in the state. Plain code, no guessing.
2. **Rules offer 2 to 4 concrete choices**, each a complete action with every value filled in, plus "do nothing", the most important first.
3. **The model picks a number** and says why in one sentence. It never writes an action or a value itself.
4. **Code checks the limits again**, then does it (automatic mode) or only shows it (watch). Limits are checked in code, right before the
   action, not only in the prompt.
5. **Everything goes into a log**: time, problem, choices, pick, reason, result. The log is everything: undo means reading it back.

Collect state at most once per second.
