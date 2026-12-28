# Internet access from a game plugin: WinHTTP under Wine and Proton

What differs from Windows, and how not to hang the game. Wine 10 and a Steam Deck Proton; from a field log and a test program run under Wine (PROVEN) unless a line says otherwise.

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## A slow answer fails after exactly 21 seconds

`WinHttpSetTimeouts` does NOT cover the wait for the response headers. Wine's default for that is 21 s (Windows: 90 s), and the failure looks like socket error 10060.
**Set `WINHTTP_OPTION_RECEIVE_RESPONSE_TIMEOUT`**, and treat 10060 as "timeout".

## Asynchronous mode under Wine 10

- The send task waits for the reply itself, and the receive timeout never fires. Enforce your own time limits in the worker.
- A request that you abandon keeps a thread and a socket until the server answers. Wait longer after each failure (exponential back-off).
- Free the request's context only on `WINHTTP_CALLBACK_STATUS_HANDLE_CLOSING`.

## Rules for any plugin

- Never join a network thread from the game's thread. Cancelling should only signal an event.
- Switch redirects off with both options (redirect policy NEVER, and DISABLE_REDIRECTS). Otherwise a secret header follows a redirect to another server.
- Windows CI and Wine behave differently. Keep the test program as a CI artifact and run it under Wine too.
- Nexus Mods allows programs that connect to the internet only if that is essential for the mod. Say so on the page, and ask the staff first.
