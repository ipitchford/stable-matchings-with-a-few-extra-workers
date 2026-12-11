# Replay receipt (release 0.1.0-candidate)

Fresh copy of the frozen candidate, run from `code/` on 2026-12-11T13:07:46Z (ended 2026-12-11T13:09:50Z):

    python3 -B run_all.py

- Interpreter: CPython 3.12.11 (via uv), mpmath 1.3.0 reportlab 5.1.3; Apple clang 21 (`cc`) for the C programs; one thread; macOS (arm64).
- Result: exit 0, every step `PASS`, ends `ALL PASS`. The package files were unchanged by the run.
- The scripts contain no `assert` statements, so an optimised run (`python -O`) performs the same checks.
- Negative control: in a separate copy, one recorded count in `code/exact/enum_3_1.json` was altered; the same command then reported `FAIL` for that step and exited non-zero.
- Not rerun at release: `--full` (regenerates the six simulation files and the n = 4 pair-class run, about 11 minutes); the lead ran it on the frozen code on 11 December 2026 (all steps PASS).
- After the replay only the DOI line in manuscript.tex, the rebuilt manuscript.pdf, the DOI lines in README.md and AI_INDEX.md (whose file list now links the files it names), SHA256SUMS and these release records changed; no code or recorded output changed.
- GitHub CI (Linux, CPython 3.12, gcc as `cc`) runs `sha256sum -c SHA256SUMS` and the quick `python3 -B run_all.py` on every push.
