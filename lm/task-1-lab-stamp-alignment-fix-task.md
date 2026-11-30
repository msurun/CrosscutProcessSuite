# Task 1: Fix lab stamp alignment logic in `alignment.py`

## Goal
The current `_sample_offset` implementation in `softsensor/src/crosscut_softsensor/alignment.py` uses a hardcoded set of offsets for "start", "end", and "middle". However, the requirement is to allow the user to provide an explicit `offset_s` in the metadata, which should be added to the base offset determined by the `meaning`. 

Specifically:
- "start" -> `window_s / 2`
- "end" -> `-window_s / 2`
- "middle" or "mid" -> `0.0`

If `offset_s` is provided in the `stamp` metadata, it should be added to these values.

## Target File
`softsensor/src/crosscut_softsensor/alignment.py`

## Rules
1. Follow R. Martin clean code (functions <=20 lines / 4 params / 3 nesting, docstrings, 2-4 line file header, specific exceptions, no duplication).
2. Do not change any other logic.
3. Use the existing `_mapping` and `_number` patterns for validation.

## Done when
- `_sample_offset` correctly calculates `base_offset + offset_s`.
- `pytest softsensor/tests/test_alignment.py` passes.

## Check Command
`PYTHONPATH=softsensor/src python -m pytest softsensor/tests/test_alignment.py -q`

## Context Files
- `softsensor/src/crosscut_softsensor/alignment.py`
- `softsensor/tests/test_alignment.py`
