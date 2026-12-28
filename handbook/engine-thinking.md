# Engine thinking

Principles that only make sense when you change a game from the inside, without its source code. Each one but the fourth is followed by the case that
paid for it. The general loop is in [how-to-think.md](how-to-think.md).

## 1. Think with portals

An engine state is a container of facets, never a monolith and never a cost to accept. When machinery you need only exists inside a state
you don't want, do not avoid the state and do not work around it: force the state as a substrate, open a portal for the one facet you came
for, and deny everything else it switches on. Any "the engine only does X while in state Y" problem has this shape.

*The case:* in Skyrim, the objects that let an NPC cast a spell with full animation exist only while he is in combat. Avoiding combat
meant no real casting. The way through was to give him the combat state, use its casting part, and shut the rest (targets, weapons,
movement) out. Combat became a substrate, not a mode.

## 2. A complete deny is what makes it safe

Forcing a state is only legitimate when, for every facet it switches on, there is a complete deny: the competing source reduced to zero
influence. So never ask "which side effects are acceptable?". Ask **"for each facet this switches on, do we have a complete deny, and
where are the holes?"**

*The case:* an overlay menu blocked the game's controls by switching off a list of control flags. The flags did not cover everything: the
favorites menu still opened on one button of the gamepad, and the closing button reached the game underneath. Emptying the list of
input events before the game reads it left no hole, and that is the version that stayed
([details](../imgui-overlay-and-input.md#5-blocking-game-input-only-emptying-the-event-array-is-complete)).

## 3. Composition, not substitution

Never swap in a whole behavior to change one part of it. Moderate per facet: the NPC keeps running his own real behavior, with the parts
you did not deny, plus what you let through.

*The case:* replacing an NPC's behavior package with one that only did the wanted thing made the old package lose its slot, fire its end
event and tear down what it had set up. The NPC froze on the spot. Taking over a single facet while his own package kept running did not.

## 4. Declare, then enforce

The client says what and where; the framework carries out the ordered steps. Enforce only what was declared. Working out the order of
steps is allowed; inventing an intent nobody stated is not.

No case is on record for this one; it is a design rule. Refuse an incomplete request with a reason, rather than filling the gap with a value
that looks, in every log, like one the client asked for.

## 5. A path that exists may never run

Disassembly proves that a path exists, not that the engine takes it. Before building on it, observe it running: a passive probe, a log
line, a count.

*The case:* five hooks were written, reviewed, built and deployed on one class of spell caster, the healing one. Every address was right. In
the next two sessions the engine built none of that class. It built them only after the claimed spell was made to classify as a healing
spell, and then rarely: 3 against 120 of the offensive kind in one eight-minute session. Everything was correct except the assumption. A
hook that only counts, put in first, would have shown it in one run.

## 6. A header is not the binary

Community headers for a game are other people's reading of the disassembly. Check every virtual function signature, offset and structure
against the binary of the exact version you target, never against the header.

*The case:* a function was declared as returning a pointer. In the binary it returns a structure, through a hidden extra argument. A probe
that only wanted to watch, and changed nothing, crashed the game through that one missing argument.

## 7. Never mask a failure

No watchdog, retry or safety net that makes a broken mechanism look like it worked. An unmasked failure is diagnosed in one test in the
game; a masked one hides and costs many. Log the failure loudly and let it fail. A chosen fallback is something else ("the framework is
not installed, so the old way is used"): it is a documented contract.

*The case:* a hook refused to install on every game version, because its self-check asked about the start of a function while the table
held the address of an instruction inside it. The game ran fine without it and everything looked right. Two habits would have
shown it at once: log every refused hook by name, and log the first real call of every installed one.

## 8. A floor is safe, an expiry is not

A minimum time ("not before") is safe with any clock. A rule such as "not refreshed for two seconds, so let it go" kills live state
whenever the thing that refreshes it is paused or slow. If one of N items is refreshed per tick, each is refreshed only every N ticks.
Use game time or a count of ticks, or let the owner release on an event.

*The case:* a wall clock kept running while the player read a menu. After ten seconds in the menu every order to every follower had
"expired" and was dropped.

## 9. A path for each game version, not a compromise for all

What is proven on one version is what ships on that version. Another version gets its own separate path with the same behavior, every
offset and id verified against its own layout. Never weaken the proven path to make one construct span both.

*The case:* three working hooks were replaced by one generic mechanism so that a single path could serve every version. It brought a
crash that ended sessions (a value written at the offset of the other version), then a hole in the input lock, then dead buttons, over three
releases. What it replaced had worked for months.

## 10. Would a real person do this?

For everything that decides how an NPC behaves: given the options the game allows, is this what a capable, well-informed person in his
place would do? Prefer the natural behavior over a convenient rule, and say where a choice departs from it and why. "What the game allows"
is wide: every action the engine has, and what installed mods add. A plan that says "the game cannot do X" names the function it checked.

## 11. The first explanation from a log is a guess

A log shows what was written, not what happened. For a frozen game, take the call stacks of all threads before you explain anything.

*The case:* a permanent freeze was blamed, from logs alone and with 70 % confidence, on a call from the wrong thread. That was fixed, and
the freeze stayed. The stacks of the frozen process then showed a lock inside the engine that was taken and never released.
