# Next implementation step: Crosscut + RougherSim (plan for local models)

Date: 2026-11-29. Author: lead (Claude). Audience: local coding models (and their supervisor).
Purpose: (1) deliver the next roadmap step, (2) measure how well local models handle
well-specified one-file tasks. Every task below is self-contained: read only the files it names.

## 0. State at the start (verify before any task)

| Repo | Path | Base | Notes |
|---|---|---|---|
| Crosscut (CC) | `C:\Users\regiz\OneDrive\Documents\Python Scripts\CrosscutProcessSuite` | `origin/main` = `be01717` | zero open PRs; #278/#279/#280 merged |
| RougherSim (RS) | `C:\Users\regiz\OneDrive\Documents\Python Scripts\RougherSim` | `origin/main` = `85e7192` = tag `rs-v0.14.0` | CC pin `tests/integration_roughersim/pin.json` = rs-v0.14.0 |

Paused work branches (all "WIP, do not merge" single commits):
- `wip/187-mpc-economic` (`dc38da3`, 35 files, +1857) - P8 8.1 economic layer in MPC.
- `wip/189-operating-envelope` (`eb70c70`, 7 files, +406) - P8 8.3a descriptive envelope.
- `wip/158-softsensor-wizard` (`c29d149`, 3 files, +28) - API slice of the soft-sensor wizard.

Known facts that shape the plan:
- exp43 (MPC vs PID, frozen protocol v1): "no demonstrated advantage", gate not passed. Do not re-tune v1.
- exp42 anomaly gate not passed: 67.27 false alarms/day (target <= 3).
- 4 L5-P6 integration rows fail at both RS pins: an approved proposal never reaches the plant
  (`tests/integration_roughersim/p6_rows.py:42`, assertion on `_writes(controller)` after `gw.approve`).

## 1. Ground rules (apply to every task)

1. Branch: `lm/<issue>-<slug>` from `origin/main` (or from the wip branch the task names). Commit locally.
   Never push, never merge, never open a PR - the lead does that after review.
2. One task = one target file unless the task says otherwise. Need to touch another file? Stop and report.
3. Tests first: write or extend the test, see it fail, then implement.
4. Quality gates before the commit: `python -m ruff check <package>` and `python -m pytest <package>/tests -q`.
   Clean code: functions <= 20 lines, <= 4 parameters, <= 3 nesting levels, docstrings, a 2-4 line file
   header, specific exception types, no duplication. Check with
   `"C:/Users/regiz/OneDrive/Documents/Python Scripts/ForemanKit/.venv/Scripts/foremankit.exe" check <file>`.
   Do not reformat code you did not change.
5. Contracts first: a change in `schemas/*.schema.json` goes together with its schema tests.
6. Data: public or synthetic (RougherSim) data only. Never plant data. Sensitivity of all tasks: `normal`.
7. GUI strings: every new key in all three of `frontend/src/locales/en.json`, `es.json`, `pl.json`.
8. Frozen experiments: the protocol README is committed before any held-out seed is run; nothing is
   tuned on held-out seeds; a miss is a valid, reported result.
9. Stop rule: the check fails 3 times in a row -> stop and report what you tried. Do not weaken a test
   to make it pass.
10. Report: at most 3 lines - `PASS|FAIL`, files changed (+/- lines), one open question if any.

## 2. Order and reasoning

| # | Task | Issue | Who | Size | Depends on |
|---|---|---|---|---|---|
| 1 | Lab "report" stamp | CC #253 | local | S | - |
| 2 | Truth vs black-box test split | RS #19 | local (mechanical) | M | - |
| 3 | L5-P6 write-path bug | (CC #53 harness) | lead | M | - |
| 4 | Finish soft-sensor wizard API slice | CC #158 | local | XS | - |
| 5 | Economic layer in MPC (8 sub-steps) | CC #187 | mixed | L | 2 (for scoring), 3 (for live rows) |
| 6 | Operating envelope 8.3a | CC #189 | local + lead | M | - |
| 7 | Soft-sensor runtime extras (4 slices) | CC #270 | local, slice 3 lead | M | 4 |
| 8 | Anomaly alarm budget | CC #160 | lead / advisor | L | - |

Why this order:
- Tasks 1, 2, 4 are small, isolated and fully testable: they calibrate the local models cheaply before
  the large task 5 is split among them.
- RS #19 comes before the #187 experiment because the economic exit criterion is scored on RougherSim
  ground truth; the split guarantees truth is read only by the scorer, never by the controller under test.
- Task 3 is safety-relevant debugging (write path) - the lead runs it in parallel; it unblocks live
  MPC rows (UAT-6 #199) but not the offline part of #187.
- #187 before #189 follows the accepted roadmap (P7 MPC -> 8.1 -> 8.3); #189 shares no code with #187
  and can run in a parallel lane.
- #160 is research with an unknown solution and two failed gates; it needs the lead or the advisor.

Parallel lanes: Lane L = laptop local model, Lane H = Linux PC (coder 27B), Lane C = lead.
Suggested start: L: task 1 -> 4 -> 6; H: task 2 -> 5d; C: task 3 -> 5a/5b/5c.

## 3. Tasks in detail

### Task 1 - CC #253: accept lab stamp meaning "report"

Goal: RougherSim #16 exports lab samples with stamp kinds start/end/middle/report plus per-sample window
start/end, report time and missing/late flags. Crosscut alignment accepts only start/end/middle.
Find the code: `git grep -n "middle" -- "*.py" | grep -i stamp` and `docs/target-alignment.md`.
Steps:
1. Tests: (a) `report` stamp with window metadata -> sample aligned to its window;
   (b) `report` stamp without window metadata -> refused with a clear reason code
   (suggested `report_stamp_without_window`); (c) existing start/end/middle cases unchanged.
2. Implement in the alignment module only.
3. If the stamp meaning is an enum in `schemas/*.schema.json`, add `report` and a schema test (separate task).
4. Update `docs/target-alignment.md` (separate one-file task).
Check: ruff + pytest of the package that owns the alignment code.
Done when: all three test groups pass and the doc describes the new meaning and the refusal.

### Task 2 - RS #19: split tests into truth-based and black-box

Goal: tests that read simulator ground truth are separated from tests that use only the OPC UA or
recording interface.
Steps:
1. Register two pytest markers `truth` and `blackbox` in `pyproject.toml`.
2. Inventory (one task): list every file in `tests/` with the interface it uses -> `docs/tests-truth-vs-blackbox.md`
   (table: file, marker, reason). Black-box = only OPC UA client, recordings or the public export contract.
3. Mechanical marking: one test file per task, `pytestmark = pytest.mark.truth` (or `blackbox`).
4. `tests/conftest.py`: fail collection if a test has neither or both markers.
5. CI: run `-m truth` and `-m blackbox` as two steps; README section.
Check: `python -m pytest -m truth -q`, `python -m pytest -m blackbox -q`; the two counts add up to the
total count of `python -m pytest --collect-only -q`.
No release is needed (tests only); the CC pin stays at rs-v0.14.0.

### Task 3 - L5-P6: approved proposal never reaches the plant (lead)

Reproduce: CC `python -m pytest tests/integration_roughersim -q -k p6` (RS at the pinned commit).
Hypotheses to check in order: (a) `gw.approve` writes through a path that `_writes()` does not record;
(b) the proposal is stale after more cycles and is refused by move/read-back limits while `decision.accepted`
is still true; (c) the approve call targets a different key than the queued proposal.
Fix in CC, add a unit test in `gateway/tests` that reproduces the bug without RougherSim. Review required
(write path = safety).

### Task 4 - CC #158: finish the soft-sensor wizard API slice

Rebase `wip/158-softsensor-wizard` on `origin/main`; files: `api/src/crosscut_api/softsensor_runtime_routes.py`,
`api/src/crosscut_api/auth/route_permissions.py`, `api/tests/test_softsensor_runtime_routes.py`.
Run `python -m pytest api/tests -q -k softsensor`, finish missing assertions, commit as `lm/158-wizard-api`.
The GUI wizard (preset, role binding, calibration, validation, deployment) is a later frontend task, not
for local models.

### Task 5 - CC #187: economic layer in the MPC steady-state target

Exit (issue): higher value than setpoint-tracking MPC on RougherSim without constraint violations.
Design: `docs/design/dml-operating-range-note.md` section 6, PRODUCT.md 4.5/4.6/7.

5a (lead) Rebase `wip/187-mpc-economic` onto `origin/main` into `feat/187-mpc-economic`. Expected conflicts:
locales (use `python C:/Users/regiz/cc-merge-locales.py`), `api/src/crosscut_api/auth/route_permissions.py`.

5b (lead) Run `python -m pytest mpc/tests runtime/tests api/tests connectors/tests -q`, and in `frontend`
`npx vitest run src/components/Economics`. Write the gap list `docs/plans/187-gaps.md`: each failing
test and each missing piece below, one line each, with the target file. That list becomes the 5d tasks.

5c (lead) Required pieces (check each against the branch):
- schema `schemas/site.schema.json`: economics block (value per CV unit, cost per MV unit, soft limits),
  default = off; schema tests.
- `mpc/src/crosscut_mpc/economics.py`: steady-state value LP; neutral economics gives exactly the tracking
  target; infeasible or unbounded LP -> fall back to the tracking target with a reason code; tie-break;
  binding limits listed for the "where and why" view.
- `mpc/src/crosscut_mpc/benefit.py`: value rate of the economic target vs the tracking baseline.
- runtime: `controllers/mpc.py`, `mpc_limits.py`, `mpc_report.py`, `overrides.py` - operator overrides and
  hard limits always win over the economic target; move/ramp limits unchanged.
- API: `controller_routes.py`, `mpc_simulation_routes.py`; GUI: EconomicsEditor, EconomicsWhy,
  EconomicsBenefit; e2e `frontend/e2e/mpc-economics.spec.ts`.

5d (local, one file per task) Unit tests, each in its own task:
- `mpc/tests/test_mpc_economics.py`: neutral -> tracking target; sign convention (positive value per unit
  = maximise); MV cost lowers the MV target; infeasible LP -> fallback + reason; soft bounds; binding list.
- `mpc/tests/test_mpc_benefit.py`: benefit zero for neutral economics; positive for a known 1x1 case
  computed by hand.
- `runtime/tests/test_mpc_controller.py`: override wins over economic target; economics off by default.
- `connectors/tests/test_site_controllers_mpc.py`: economics block parsed, invalid values refused.
- `api/tests/test_controller_economics_routes.py`: permissions (viewer cannot edit), validation errors.
Then implementation fixes for failing tests, again one file per task.

5e (lead, review) Safety: the economic target must stay inside hard CV/MV limits and overrides in every
cycle; add a property-style test over random limits. Editing economics on a controller with active writes
follows the owner rule for second-person approval (see section 5).

5f (lead writes, local may draft) Frozen protocol `experiments/exp44_mpc_economic/README.md`:
- compare economic MPC vs setpoint-tracking MPC with the exp43 v1 tuning, RS pinned rs-v0.14.0;
- metric: value rate from RougherSim ground truth (scorer only, `truth` tests from task 2);
- constraint: CV-limit violation seconds of economic MPC <= tracking MPC;
- pass: median value ratio > 1 and win share >= 0.75 on held-out seeds, constraint met on every seed;
- seeds: development 440001-440004, held-out 441001-441008 (first `git grep -n "44000\|44100"` in both
  repos to confirm unused);
- prices: illustrative public numbers, labelled as such in the README.
Commit the README (freeze) before running held-out seeds. Results go to a separate PR, pass or miss.

5g (frontend agent with npx, not a local model) GUI and e2e; locales in en/es/pl; axe check in e2e.

5h (lead) PR split, in merge order: (1) schema + connectors, (2) mpc core + tests, (3) runtime,
(4) api, (5) frontend + e2e, (6) exp44 protocol, (7) exp44 results. CI green on each.

### Task 6 - CC #189: descriptive operating envelope (8.3a)

Rebase `wip/189-operating-envelope`. Files: `anomaly/src/crosscut_anomaly/operating_envelope.py`,
`anomaly/tests/test_operating_envelope.py`, `api/src/crosscut_api/operating_envelope_routes.py`,
`api/tests/test_operating_envelope_routes.py`, `docs/PROVENANCE.md`.
Requirements: conditional quantiles of the outcome against chosen operating variables per operating mode;
data coverage (row count) per cell; cells under a minimum count are refused, not interpolated; output
labelled "observed, not causal". Tests on synthetic data with known quantiles (fixed seed).
Check: `python -m pytest anomaly/tests api/tests -q -k envelope`. GUI is a later task.

### Task 7 - CC #270: soft-sensor runtime extras (one slice per PR)

Order: (1) uncertainty band on the published value; (4) inputs bound through catalogue roles (presets #155)
instead of `input_tags`; (2) residuals (value vs lab, value vs backed instrument) fed to anomaly detection;
(3) optional write of the value through the gateway (confirm/supervised, existing write path only) -
slice 3 by the lead, review required. Each slice: tests + GUI string keys.

### Task 8 - CC #160: anomaly alarm budget (lead / advisor)

Targets: <= 3 false alarms/day, >= 70 % detection, <= 10 % unscored rows, on a public dataset with long
regimes. Candidates: persistence/hysteresis per tag, a per-day alarm budget allocator, coverage fixes for
unscored rows. New frozen protocol (exp45) with fresh seeds; exp40-42 results stay as recorded.

### Later (not in this step)

RS #20 second flowsheet (tanks or heat exchange; ADR first), CC #152 worklist benchmark, #161/#162/#191,
#84 stiction data. Owner items: UAT #194-#200, #210 iFIX VM trial, #32 UaExpert/ABB.

## 4. Recommendations

- Give a local model one target file plus at most 3 context files and the exact check command; keep tasks
  under ~150 changed lines. Prefer test-writing and mechanical tasks (5d, RS #19 marking).
- No frontend tasks for local models (npx in verify is unreliable); use a frontend agent.
- The lead reviews every diff before it reaches a PR; agents never merge or push.
- Safety and shared interfaces (gateway write path, schemas, approval rules) always with review.
- Re-pin CC to RougherSim only on an RS release; task 2 needs no release.
- Keep `docs/HANDOFF.md` current at each finished task (rewrite to state, drop finished points).

## 5. Owner decisions needed

1. Does an economics edit on a controller with active writes need second-person approval (recommended:
   yes, same rule as loop/controller changes with active writes)?
2. Illustrative prices for the RougherSim demo (copper value, reagent and energy cost) - accept public
   illustrative numbers?
3. exp44 compares with tracking MPC only (as the issue says) or also with PID (exp43 showed MPC loses on IAE)?

## 6. Evaluation sheet (fill one row per task)

| Task | Model / host | Attempts | Check result | Lines +/- | Files outside scope | Lead fix-up lines | Notes |
|---|---|---|---|---|---|---|---|
| 1 |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |
| 4 |  |  |  |  |  |  |  |
| 5d |  |  |  |  |  |  |  |
| 6 |  |  |  |  |  |  |  |
| 7 |  |  |  |  |  |  |  |

Scoring: PASS on first attempt = 3, PASS after fixes = 2, PASS after lead fix-up = 1, FAIL = 0;
minus 1 for any file outside scope or a weakened test.
