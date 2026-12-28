# How Skyrim loads its plugins at startup, and what it costs

Threads, functions, measured times and shared state of the data load, and of cell streaming. Skyrim 1.6.1170; ids are Address Library ids, RVAs are image-relative. From the disassembly (READ) unless a line says otherwise. None of these addresses is in a published release.

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Short answers

- **One worker thread does the whole load, one plugin after the other.** The main thread only pumps window messages.
- **It cannot be made faster by unpacking ahead or by loading records in parallel** (see the dead ends).
- Where the time goes, one run of 117.3 s with about 3,500 plugins and 1.34 million records under Proton (PROVEN):

| Part | Share |
|---|---|
| `Load` bodies per form type | 37.6 % |
| InitItem pass after the plugin loop | 34.6 % |
| rest of LoadFiles (opening all files, archives, navmesh graph) | 17.8 % |
| record dispatch | 4.8 % |
| per-plugin loop | 3.4 % |
| `ReadData` copies | 1.0 % |
| inflating compressed records | 0.7 % |

Do not conclude that file access is cheap: the `ReadData` row leaves out the system calls that fill the buffer. Another measurement saw 35 to 55 % of that thread's CPU time in the kernel under Proton (many tiny reads).

## What happens per file and per record

Per file: open, master table, then for each record: read the header, remap the FormID, `LookupByID` (is it an override? not done for the first file), create or clear the form, `Load`, add it to `formArrays[type]`, register the editor id.
**An override replaces the whole form** (ClearData + InitializeData). `CELL`, `WRLD` and `DIAL` use `LoadPartial`, which merges.

## Functions

| Function | id | RVA |
|---|---|---|
| main init, starts the InitTESThread | 36548 | 0x641190 |
| init body on that thread | 36553 | 0x642BD0 |
| LoadFiles (name inferred) | 13753 | 0x1B96E0 |
| per-plugin loader | 13760 | 0x1BB6C0 |
| per-record dispatcher (has a fifth stack argument) | 13763 | 0x1BBAA0 |
| `form->Load` wrapper | 13690 | 0x1B11F0 |
| AddFormToDataHandler | 13693 | |
| InitItem pass | 13784 | 0x1BE0F0 |
| `TESFile::OpenTES` / `CloseTES` | 13931 / 13933 | |
| `TESFile::SeekNextForm` | 13979 | 0x1C7D30 |
| read record header, remap FormID | 14033 | |
| `TESFile::ReadData` | 13991 | |
| inflate a compressed record | 14032 | 0x1C9790 |
| `TESForm::LookupByID` | 14617 | 0x1E01A0 |
| `TESForm::AddCompileIndex` | 14667 | 0x1E1640 |
| form map / its lock | 400507 / 400517 | |
| editor id map / its lock | 400509 / 400518 | |
| `BSThread::Create`, where all engine threads come from | 68261 | 0xCC9F10 |

14667 is NOT `LookupByID`, as a first version of the notes had it.

`TESForm` vtable slots: 4 InitializeData, 5 ClearData, 6 Load, 7 LoadPartial, 0x13 InitItemImpl, 0x32 GetFormEditorID, 0x33 SetFormEditorID, 0x34 IsParentForm, 0x38 SetFormID.

## The InitItem pass

`InitItemImpl` (vtable +0x98) turns the FormIDs stored in a form into pointers.
- Order: default objects, all FLST, then `formArrays[0..0x89]` by ascending type (without SCPT 0x13, WRLD 0x47, FLST 0x5B), actor values, NPC_ and RACE passes, NavMeshInfoMap, worldspaces, interior cells, final steps.
- `formArrays[t]` is a BSTArray at `TESDataHandler` +0x10 + t x 0x18. Placed references are not in it, except ACHR, NAVI, NAVM and LAND. CELL goes to `interiorCells`, REGN to `regionList`, REFR to its cell.
- Most bodies return when `formFlags` bit 3 (kInitialized) is set. NAVI, CELL, SMBN and ACHR do not check.
- The per-form virtual call is at 0x1BE221 (`FF 90 98 00 00 00`, rcx = form, sil = type). The runtime path 13785 calls 13784 too, so tie a hook to the startup call at 0x1B9A43.

### Not thread safe: InitItem bodies that write shared state without a lock

Important for anybody who calls InitItem or creates forms on another thread.

| Type | Writes |
|---|---|
| WEAP, ARMO | initialize their template form first (same type, no atomic claim) |
| DIAL | initializes all child INFOs, writes into the quest's topic map (25089) |
| INFO | global maps 369960, 369965, 369986, list 401560 |
| NPC_ | preset list 401428/401429; for form 7 the player singleton +0xB40 |
| SCEN, DLBR | the quest's scene array / branch map |
| SMBN, SMQN, SMEN | the parent's child array, in order |
| SNDR | a global array and the audio manager |
| SNCT | global table 401173 |
| ACTI, TACT, FLOR, FURN | global map 360168 (through 17697) |
| QUST | global maps 369291, 369292 through the alias init (24014) |
| RACE | 369795 |
| RELA | 369313 and both NPCs' arrays |
| MOVT, COLL, MATT | global maps (23730, 20732, 20974) |

A first pass called seven of these safe, because the tool only listed the globals and nobody read the calls.
A worker thread that runs such code must copy the loader's TLS values +0x768, +0x5DB and +0x670. The scrap heap is per thread and never freed: use a lasting pool.

## Dead ends for a faster startup

- **Inflate records ahead on worker threads:** the only clean cut, and useless, because inflating is 0.7 % of the time.
- **Run the `Load` bodies in parallel:** impossible. Each one reads from the shared file cursor, registers the form before it reads the first subrecord, and some keep state in globals (NPC_ conditions 401439; the current CELL, WRLD and DIAL in 400461, 400462, 401555).

## Cell streaming and loading a save

- IOManager (singleton 411121, vtable 238133) is a BSTaskManager (constructor 75630) with ONE worker thread (inferred from its argument) and a priority queue.
- Finished tasks are processed on the MAIN thread inside a time budget per frame (`iPostProcessMilliseconds*`). **So the frame rate during a loading screen changes the loading time.**
- Save: LoadMostRecentSaveGame 35766, `BGSSaveLoadManager::Thread` vtable 206620.

## Method: what does a virtual function write, for all form types?

The table of unsafe InitItem bodies was made by a script (`vslot_audit.py`; not published yet) that works on any MSVC x64 exe with RTTI. The method, for whoever builds it again:
1. RTTI type descriptor -> complete object locator -> vtable -> the slot; follow a leading `jmp` thunk.
2. Function bounds from `.pdata`; merge chained unwind chunks into their root.
3. For each function list the calls, writes to globals, lock prefixes, TLS use, indirect jumps, and global addresses given as arguments. Go down three call levels.

What it cannot see: virtual calls, and writes through pointers stored in a form. **"No finding" does not mean "safe": read the bodies.**
