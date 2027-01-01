# Open questions

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

Nothing on this page is settled. Do not quote one side as a fact. If you settle a point, write down how, and move it to its page.

## Where two readings disagree

### 1. Does a hand scan protect a site when the player leaves?

- Seen in the game: a scanned site was removed like any other when the player left the planet.
- READ: route R2 skips a site record whose byte +0x30 is set, and a real hand scan sets that byte.
- Probably both hold. The test stored the scan with the engine's function for **markers** (0x13070C0), which does not set the
  byte. **Test that would settle it:** scan a far marker with the real hand scanner, leave, come back.

### 2. 33 or 34 of 38 sites removed

The same run is counted as 34 of 38 in one note and 33 of 38 in another. Nothing depends on it.

### 3. Which route deletes by age

An older reading says that route R1 itself deletes by age. The later one puts the age rule in R4, which is called inside R1. These
pages use the later one.

### 4. How long is a day on a moon

For a spin of 0 the wait code uses 24 h, Papyrus `Planet.GetDayLength` returns infinity, and the orbit formula gives another
number. Which one matters depends on the function you follow.

### 5. Two mods, two counts

- Dark Universe - Takeover: one note says that it edits three planet content branches, the later record count says nine `PCBN`. The
  first may count overridden vanilla branches, the second all `PCBN` records.
- POI Variations: 51 locations, but 43 site layouts. These are also two different counts.

### 6. The read lock 0x22CC350

One reading uses it for the planet state and the form arrays, another warns against it. Both hold: it is right there, and wrong
for the planet content manager's lock at +0x300, which has no read form. The function that releases the read lock is not
recorded.

### 7. Container menu mode 1

The call site 0x1EAE022 (container filter, mode 1) is patched by a released plugin, but mode 1 was never seen. The first
explanation, pickpocketing, was withdrawn. Corpses open in mode 0.

## Read, but not settled

- The thread of `ObjectScannedEvent`, and of a save from the system menu.
- The meaning of map marker flag bit 9.
- The function that walks the content tree and picks a leaf. Candidates: 0x18B98B0, 0x18B79C0.
- Whether a content branch remembers its placed sites over a save.
- The parameter block of 0x5A0520 (create a reference).
- Whether the HUD draws the [message sent from native code](events.md#show-a-hud-message).
- How far an enemy really notices the player. The [range is read](combat-ai-data.md#seeing-hearing-losing-the-player) as 90 m indoors;
  what the light and angle factors leave of it was never measured.
- Whether deletion route R5 (landing places) ever asks in normal play.
- Whether the six travel call sites on [known-hooks.md](known-hooks.md#travel-all-installed-none-ever-seen-to-fire) fire.
