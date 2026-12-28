# Paper fidelity minimal generator (recovery1)

This is a local-only, evidence-bound renderer for the 35 newly and independently paper-reviewed ordinary articles B81–84. It never writes Git or performs a publish. The source baseline must be the approved master `31ca4ae637cb11129f0cea49a61a860ade36f27e`. All 31 old and 38 recent refused IDs are excluded, together with the 3 partial new paper scopes and the 3 B83 items lacking new original/science changes. Prior historical text, access fields, all image files and old notes retained. New modern corrections are separate and anchored to final original paragraphs. Existing old annotation-anchor suggestions are explicitly deferred, not falsely treated as moved or duplicated.

Replay from an exact approved checkout (single/whole/vol/search/entries and reader app) into an EMPTY output:

```sh
python paper_fidelity_minimal.py --repo /path/to/approved/checkout --scope scope-guard-v9.json --decisions accepted-decisions.json --out /path/to/empty-candidate --base-ref 31ca4ae637cb11129f0cea49a61a860ade36f27e --previous-version reader-paper-fidelity60-20261228-ch --version reader-paper-recovered1-20261228-c0 --allow-extb --strict
SWHY_REPO_ROOT=/path/to/approved/checkout PYTHONPATH=. python -m unittest discover -s . -p 'test_*.py' -v
```

The replay receipt lists exact before/after Git blob and SHA256 for each changed file. The `scope-guard-v9.json` is reconstructed from durable/recorded v9 evidence; it is a strict scope filter, not extra content or an access policy. Old protections remain unchanged. Static figure anchors are mapped once; the production loader reads the current static anchor and dynamic/print do not remap. JS Ext-B support uses codepoints and preserves old BMP/Ext-A outputs and TTS guards. A prior search row with pure paragraph-boundary changes stays untouched; exact preexisting folded or newline-separated body is preserved and changed only where grounded source text changes. Any unresolvable source mismatch blocks the article rather than overwriting.

Paper-source receipts: all 80 new physical-paper checks are recorded, 77 whole and 3 partial (explicit non-public). The 35 candidate decisions are the only runnable item set. B81 earlier JPEG render files were not retained; its exact PDF SHA, page coordinates and observed scope are recorded, not fabricated. Other fresh original page render hashes and source evidence are in their respective receipts. Original 14 PDFs were restored exact from authorized Git. Production publication requires independent real static/book/dynamic/print/TTS verification and normal formal approval; a local PASS is not an online release.
