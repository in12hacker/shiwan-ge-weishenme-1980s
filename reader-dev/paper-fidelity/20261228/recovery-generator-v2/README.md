# Paper fidelity minimal generator (recovery2)

43 new independent full-paper candidate IDs B85–88. Approved source master `a2fce0e6463ba3741dfa630b4bf7f1a500a42e47`; no earlier refusal (31+38) or already published target. Entire old generator-v1 and audit remains untouched. Source scans all 14 exact, current source data/HTML verified against Git before any edits.

Replay from approved checkout into an EMPTY output:

```sh
python paper_fidelity_minimal.py --repo /path/to/approved/checkout --scope scope-guard-v10.json --decisions accepted-decisions.json --out /path/to/empty-candidate --base-ref a2fce0e6463ba3741dfa630b4bf7f1a500a42e47 --previous-version reader-paper-recovered1-20261228-c0 --version reader-paper-recovered2-20261228-c1 --allow-extb --strict
SWHY_REPO_ROOT=/path/to/approved/checkout PYTHONPATH=. python -m unittest discover -s . -p 'test_*.py' -v
```

Potential old search extra interstitial text is preserved; fallback only allows exactly one occurrence of EACH old original paragraph in order, edits only intended original full paragraphs, and rejects overlap. Pure paragraph-boundary repairs leave search characters unchanged. Legacy safety source paragraphs without src class are recognized only if explicitly labelled source with HTTPS href; multiple actual body paragraphs still block. Two historical labels of the exact same old safety text+sources may remain as originally rendered per surface and never generate duplicate text. Ext-B app support is idempotent on the approved current version, and no shared app byte is changed in this candidate. All original image bytes/order remain. Existing modern old-card anchor suggestions and unresolved original boundary/attribution issues are explicitly deferred rather than falsely counted as fixed.

The durable package includes 80 new scope records (78 whole,2 partial), 43 exact proposed decisions, 34 no-change items and 1 author-uncertain deferred, plus machine replay files. Local replay/independent candidate checks do NOT imply published. Current previous B81–84 actual live 35 verified independently; archived original 14 unchanged and old refusal69 not changed. Normal formal approval & actual reader required for any new publish.
