# Before you call something "unknown" or "not possible"

Work through this list first. PROVEN as an order that works: most questions end before step 5.

1. **Is a hook needed at all?** Perhaps a record, a condition or an event already does it.
2. **Read the SKSE64 source** of the Papyrus function that does the same. It shows the engine call and its arguments.
3. **Look at the ids published in maintained open mods.** An address is a fact; the code is not yours. Mind the license: read a GPL project for facts
   only.
4. **Check the id** against the Address Library AND the exe ([how](hook-site-verification.md)).
5. **Instrument.** One passive, read-only probe ([rules](hook-site-verification.md#passive-observation-probes-the-rules-that-keep-them-passive)).
6. **Read the source of the framework** that solves a related problem (SPID, DAR/OAR, powerofthree's plugins).
7. **Dump the vanilla record** that already does it and compare it with yours ([how](esp-without-xedit.md)).

Installed modlists hold the full `.psc` sources of SKSE, PapyrusUtil and powerofthree's Papyrus Extender. For "which script or plugin does this?" ask the load
order itself with [lodebug](tools/lodebug/README.md).

Then see [dead-ends.md](dead-ends.md): somebody may have tried your idea. If it stays unknown, write down what you checked. That is a finding too
([how](handbook/start-here.md#how-to-record-a-finding)).
