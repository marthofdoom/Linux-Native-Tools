# How to think

Every hard problem gives way to the same steps. Take them in order, and go round again until the cause is proven.

1. **See it fail first.** If you can't reproduce the problem, find out why: that is your first clue.
2. **Separate what you know from what you assume.** Known: you ran it, read it in the real source, or measured it. Notes, names, comments, headers and memory are assumptions.
3. **Never invent a name.** An API, a symbol, an address, a command, an option: if you cannot find it in the real source before using it, you don't know it. Not there means it does not exist. Write the question down, don't guess.
4. **Ask why it happens, not how to make it stop.** Name at least two possible causes, even if one looks obvious.
5. **Say what you expect, then look.** For each cause: "if this is it, I will see ...". Do the cheapest check that tells the causes apart.
6. **Believe the result, not the idea.** A surprise means your picture is wrong somewhere: find where before you go on. You are more likely to be wrong in the exact spot you set out to defend.
7. **Rule out for good.** Write down what is ruled out and by which check. Retry only if something new speaks for it.
8. **A path that exists may never run.** See it run before you build on it: a log line, a print, a test.
9. **Stuck means a wrong assumption.** After three checks that brought nothing new, test the assumption everything else rests on. Then see how others solved it, or solve the smallest piece alone.
10. **Change the cause, not the symptom.** Change what leads to the result; don't force the result and undo it after. If an address, offset or name doesn't match the real thing, stop with a clear message instead of picking another plausible value. Never make a failure look like success.
11. **Prove the fix.** It fails without your change, works with it, and you can say why. "It builds" is not "it works", and "the test passed" is not "it works for the user".
12. **Look for what you did not expect.** Files outside the task, new files, deletions, moves. Name the one to five places you are least sure of. "I am not sure" is a good answer.
13. **Leave it easier for the next one.** Write down the cause, the proof and the dead ends.

When several ways are open, act as a capable, well-informed person would, not what is convenient. You have time: ten small checks that each teach something beat one big guess.
