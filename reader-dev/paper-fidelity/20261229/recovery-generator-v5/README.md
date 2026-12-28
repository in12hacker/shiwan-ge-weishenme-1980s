# Paper fidelity minimal generator (recovery5)

37 exact independent ordinary source-supported changes B99–105; 24 previous approved real revisions and 13 net-new. All 53 candidate paths independently checked and normal native approvals exact. Original paper statements, prior media and protection remain. The legacy search index can contain old non-consecutive paragraph order (e.g. geology062 p3 is last); now only uniquely found non-overlapping exact original paragraph replacements, applied by actual existing string offset, preserve all old ordering/ancillary bytes; duplicates and overlaps still fail. Animal B102 supplied full pinyin for narrow changes: verified unchanged before/after phonetics exact; only changed substring's actual matching phonetics used. The narrow subsequent existing correction anchor-only function has an exact old record+old/new paragraph SHA and raw static card hash guard; not used in B99–105. Nine tests pass.

Local replay from approved 663ecea9faaf462a8e127dd4cece3ed556263256:

```sh
python paper_fidelity_minimal.py --repo /path/to/checkout --scope scope-guard-v13.json --decisions accepted-decisions.json --out /path/to/empty-candidate --base-ref 663ecea9faaf462a8e127dd4cece3ed556263256 --previous-version reader-paper-recovered4-20261228-c3 --version reader-paper-recovered5-20261229-c4 --allow-extb --allow-revisions 数学_1/009 数学_1/033 数学_1/124 医学_1/008 医学_1/011 医学_1/017 医学_1/023 医学_1/039 医学_1/040 医学_1/089 医学_1/134 地学_1/062 地学_1/068 地学_1/081 地学_1/095 动物_2/036 动物_2/062 动物_2/086 动物_2/123 医学_1/002 医学_1/003 医学_1/044 医学_2/032 医学_2/094 --strict
python native_exact_patches.py /path/to/empty-candidate
SWHY_REPO_ROOT=/path/to/checkout PYTHONPATH=. python -m unittest discover -s . -p 'test_*.py' -v
```

This is local code and separately verified evidence, not authorization to publish new candidates. All old 69 refused IDs remain untouched.
