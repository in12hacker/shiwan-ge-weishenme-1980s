# Reader recovery and resume cursor — 2026-12-24 05:58 CST

Authoritative rules: `reader-dev/ART-ACCEPTANCE.md`, blob `32455a59dfc09ea769a98070b91132585de21bb2` in `reader-development`. Use this on every fresh checkout and reviewer start.

Source: public upstream original book PDFs; keep all 14 byte-identical. Stable inventory: `reader-dev/boundaries/source-range-ledger-1564-1829.json`. The science-main denominator is 1,918 distinct stable articles including restored independent questions.

| Stage | Durable/verified state |
| --- | --- |
| 1593 | Published master `029ac82c9daa6ed007d2913be045984a3f37b8f7`, Pages `4d5c536ebd4546ed39f7fd804b428ba5498cb3eb`; workflow 51446763020 success; 1,555/1,918 main science illustrations independently verified online. |
| 1603 | Master `28dab5c8dad7cbf07df678c6a55779d29c76a9cb`, Pages `9a75f1242103a76ca16ced22acfe9ff12fa0c6d6`; workflow 51447462636 success, awaiting independent live byte comparison. 10 main, 4 historical. Durable source and decisions in `reader-dev/1603/` including `science-review.json`, `manifest-physics1-022.json`, `physics1-022.png`. |
| 1613 | 10 main + 10 historical independently accepted, combined candidate independently passed. Not yet committed to public branches or verified online. Next release stable IDs `物理_1/023–032`. Persist these approved assets and receipts before publication. |
| 1623 | Next science production/review cursor: `物理_1/033–042`. Do not mark complete or count until final independent review and online verification. |

Recovery: use the published branch for reading integrity and the development branch for standards, approved source images, manifests/decisions, source citations, and precise reconstruction tools. In each accepted batch, explicitly identify one main-image manifest per stable article and its SHA-256; compare with the review JSON. Record historical-paper and safety-only images separately. Validate actual publication commits and a representative exact-byte sample at the deployed site. Never infer deployment from an upload or from an isolated draft.
