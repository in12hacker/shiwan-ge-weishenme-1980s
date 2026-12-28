# Paper fidelity minimal generator (recovery3)

24 exact independent new differences B89–93, including FOUR previously approved ordinary articles with newly proved paper discrepancies; only 20 unique would increase coverage if later published. Three old draft-only ordinary articles now have actual exact paper proof, and 115 independently double-confirmed author-only correction (no body/page change). All 69 refused old IDs remain excluded. 062 is explicitly deferred: a current approved source paragraph has 279 Han and zero original pinyin, and existing safety-related text; do not manufacture or force a change.

Reproduce into an EMPTY output using approved exact checkout `0d764a974cd267fbf4af45cd488e42ec708c8597`:

```sh
python paper_fidelity_minimal.py --repo /path/to/approved/checkout --scope scope-guard-v11.json --decisions accepted-decisions.json --out /path/to/empty-candidate --base-ref 0d764a974cd267fbf4af45cd488e42ec708c8597 --previous-version reader-paper-recovered2-20261228-c1 --version reader-paper-recovered3-20261228-c2 --allow-extb --allow-revisions 动物_2/072 动物_2/075 动物_2/085 动物_2/100 气象_1/100 气象_1/113 气象_1/122 天文_1/115 --strict
SWHY_REPO_ROOT=/path/to/approved/checkout PYTHONPATH=. python -m unittest discover -s . -p 'test_*.py' -v
```

New revision scope requires explicit stable IDs and an eligible prior-approved ordinary or old unrendered ordinary draft state, or the independently proved author uncertainty; rejected states always fail, including if explicitly supplied. All source/py/HTML/figure/old data protection validation stays strict. Author-only edits preserve body and all other metadata. Current shared Ext-B reader is idempotently preserved. New scope evidence B89–92: 72 actual full-paper checks, 26 without any candidate, 22 with existing electronic record and no newly found difference, 24 newly proved differences including 4 prior-approved revisions; B93 clarifies one previously full author's uncertainty, not a new paper count. B91 historical medicine evidence lead file is not counted as whole absent current provable scope.

This code/receipt package is not a production deployment. Independent reader acceptance and normal native approval required for every release.
