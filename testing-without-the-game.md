# Testing and tuning without playing

## A simulator for tuning

PROVEN as a procedure (combat tuning of MFO). How well a simulator predicts the game is a question of its own for every mod.

1. **It compiles the mod's REAL decision code,** linked natively for Linux. Only the world around it is a model. Never write the rule under test a second time.
2. Same command + seed + binary = the same output, on any number of threads. Test that.
3. Label every constant: measured (with the log or record it came from) or assumed. Vary the assumed ones and see whether the ranking of the results flips.
4. What you tune comes from outside (a file or an argument). The program itself prints the list of its content.
5. A mode that always makes the best possible choice shows how much is left to gain.
6. Results compare only inside one round (same parameters, same seeds). Hold back a test set, split by hash, and use it once.
7. A faster second implementation (GPU, table) needs an equality test against the reference before its numbers count.
8. The acceptance test uses the exact command line the tuner uses.
9. A runner limits ALL retries by construction, or one failure loops for hours.

## Save data without the game

Keep the codec of a co-save record free of CommonLib. Then g++ on Linux can test the round trip, old versions and downgrades, with sanitizers on
(PROVEN; pattern: `tools/flwr_byte_test/` and `tools/mcls_byte_test/` in github.com/marthofdoom/MFO). Comparing two builds of a plugin:
[proving-a-refactor.md](proving-a-refactor.md).

## The game without taking the desktop

Skyrim can run on its own headless KWin display (`kwin_wayland --virtual --xwayland`), so that a test does not take the screen (PROVEN). Probes and self-tests in
the game: [passive probes](hook-site-verification.md#passive-observation-probes-the-rules-that-keep-them-passive).

## Reading the result

- Log EVERY term of a formula that comes out wrong, then calculate with the logged values whether the suspected cause gives the wrong number.
- Before you call a value broken, check that the display reads the same store as the logic.
- "The feature is missing" can mean that it never shipped. Look into the released files first.
