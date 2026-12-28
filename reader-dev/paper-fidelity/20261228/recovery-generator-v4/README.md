# Paper fidelity minimal generator (recovery4)

Actual previous release B89–93: 36/36 HTTP exact and 24/24 real Chrome on 52329770575; 20 net-new + four earlier ordinary revisions; 1116 unique actual online. Current 42 candidate uses 33 explicit prior-approved ordinary revision IDs plus 9 new IDs, 79 new complete and one explicitly partial scope review; no prior rejected 69 and no partial entered. Math016 second boundary was already original paragraph end; exact independent reviewer clarified skip redundant split. All original historical statements and existing safety/figures retained.

Local replay, no network or publication, against approved exact checkout ec999beb3ffda5c99979a47ad8142bf9a5b78e1d:

```sh
python paper_fidelity_minimal.py --repo /path/to/checkout --scope scope-guard-v12.json --decisions accepted-decisions.json --out /path/to/empty-candidate --base-ref ec999beb3ffda5c99979a47ad8142bf9a5b78e1d --previous-version reader-paper-recovered3-20261228-c2 --version reader-paper-recovered4-20261228-c3 --allow-extb --allow-revisions 动物_2/101 动物_2/104 动物_2/109 动物_2/111 动物_2/112 动物_2/114 动物_2/115 动物_2/117 动物_2/118 动物_2/120 动物_2/121 动物_2/122 医学_1/016 医学_1/021 医学_1/027 医学_1/043 医学_1/068 医学_2/001 医学_2/005 医学_2/053 地学_1/013 地学_1/014 地学_1/031 地学_1/033 地学_1/038 地学_1/042 地学_1/046 地学_1/048 数学_1/004 数学_1/007 数学_1/015 数学_1/016 数学_1/023 --strict
python native_exact_patches.py /path/to/empty-candidate
SWHY_REPO_ROOT=/path/to/checkout PYTHONPATH=. python -m unittest discover -s . -p 'test_*.py' -v
```

The native patch encoder checks exact old/new Git blob and SHA256, all article/TOC/search scoped differences, exact replay in Unicode then JS UTF-16 offsets; never writes a Git ref. Previous authorization and independent reader acceptance do not transfer to a new candidate. Development package is not a release.
