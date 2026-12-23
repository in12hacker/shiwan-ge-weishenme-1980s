# Reader recovery and resume cursor — 2026-12-24 06:15 CST

Authoritative instructions: root `AGENTS.md` on `reader-development`, and `reader-dev/ART-ACCEPTANCE.md` (blob `32455a59dfc09ea769a98070b91132585de21bb2`). Fixed reviewers must read these before any batch. They were independently recovered and verified from Git, including an actual approved source image and matching SHA-256.

Public source: original upstream 14 paper PDFs, preserve their exact bytes and all stable article IDs. Source range ledger: `reader-dev/boundaries/source-range-ledger-1564-1829.json`. Denominator: 1,918 independent articles including restored questions; count only independent main science illustrations, never historical paper or safety-only auxiliaries.

| Batch | State |
|---|---|
| 1613 | Actual published master `f82b494e71ecafb0c65d414ff9e0335c4e86a958`, Pages `53bce4a0eb860512741326a03920ef871dd295d7`, workflow 51449351175 SUCCESS and sampled live bytes matched. Coverage 1,575/1,918 = 82.12%. Original sequence through 物理_1/032. |
| 1623 | 物理_1/033–042, 10 modern science plus 8 historical paper, all independently accepted. Public candidate 37 paths (4 public archival removals). Not yet verified published. Source package in `reader-dev/1623/` when this commit completes. |
| 1633 | 物理_1/043–052, 9 science-main plus 1 civilian reading safety auxiliary excluded from numerator; 5 historical paper. Independently accepted final after 046 historical image placement repair. Public candidate 31 paths. Not yet published. Source package in `reader-dev/1633/` when this commit completes. |
| 1643 | Next active original sequence 物理_1/053–062. Production and independent scientific review in progress, no contribution to live count until validated. |

Keep the public projected edition and durable development branch separate. Update this cursor atomically in each source backup commit; validate every new public ref/tree/actual deployment; never equate successful upload or editing with an accepted delivery. Original PDF/image archive preserved. Resume by stable ID and verify actual branch before allocating any new work.
