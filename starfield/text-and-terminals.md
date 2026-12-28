# Text on slates, books and terminals

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

Trust for this page: READ.

## One record is one text

- `BOOK`: slates, paper, audio logs. The text is `DESC`.
- `TERM` -> `TMLM` menu records: `BTXT` body, `ITXT` / `UNAM` items.
- A placed object has **no text of its own**. For two different texts you need two records.
- What can differ per placed object are the variables in the text.

## Variables

Tags such as `<Token.Name=Label>`, `<Token.Value=Label>`, `<Token.ValueInt=Label>` and `<Alias.CurrentName=Label>` are replaced
by one function for all three menus: 0x54E640 (45598) `(ExtraTextDisplayData*, text)`, extra data type 0x96 on the reference.

| Need | Function (id) |
|---|---|
| add a label and its value | 0x54E980 (45600) |
| the same from Papyrus | `AddTextReplacementData` 0x20684D0 (118228), `AddTextReplacementValue` 0x2068790 (118230) |
| display name of a reference | 0x54E020 (45595), the same extra data |
| slate menu | 0x15E3270 (91534) |
| book menu | 0x1E9DCF0 (113534) |
| terminal menu | 0x16F8A70 (95326) |

Terminals also have `AddDynamicMenuItem` and `AddDynamicBodyTextItem` in Papyrus.
