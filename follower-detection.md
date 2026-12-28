# Who is the player's follower right now?

Native detection of active followers, and why `IsPlayerTeammate()` alone is wrong. Skyrim 1.6.1170; adding, removing and adding a follower again was seen to work over three cycles with a check every 2 s (PROVEN).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

**List the candidates:** walk `RE::ProcessLists::GetSingleton()->highActorHandles`. Keep `ActorHandle`, never `Actor*`, and resolve it again when you act. Papyrus: `PO3_SKSEFunctions.GetPlayerFollowers()`.

**`IsPlayerTeammate()` is necessary but not enough:**

| Follower | What happens | How to recognize the dismissal |
|---|---|---|
| Inigo | sets the teammate flag and does NOT clear it when dismissed | actor value `WaitingForPlayer` == -1 |
| Vilja | same | her own `DismissedFollowerFaction` |
| Tindra | same | rank 0 in her own follow faction |
| pet frameworks | the opposite: a follower without the flag | `PetFramework_PetFollowingFaction` rank 1 or higher |

Order of tests that works:
1. Quick exclusions: dead, disabled, deleted, is the player.
2. Teammate flag.
3. A table of exceptions that take the status away again.
4. If you want them: exceptions that grant it without the flag.

Look the exceptions up in the present load order, and treat a missing plugin as normal (a debug line, not an error).
