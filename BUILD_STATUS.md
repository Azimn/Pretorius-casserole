# Casserole V1.0 execution ledger

2026-12-08: construction started on integration/casserole-v1. **UNQUALIFIED.**
The design remains normative. Do not merge or tag as release.

| Step | State | Evidence / remaining work |
|---|---|---|
| 1 | Partial | Exact historical brain PR 109 head, dialogue main and transitive Ipseity pinned. PR 109 merge verified; subsequent release evidence conflicts, so certification provisional. License files absent at donor roots. No donor suite execution in this environment. |
| 2 | Partial | Python package, installation scripts and dependency checkouts present; dependency wheel hashes and config schemas pending. |
| 3 | Partial | Actual donor local_turn, subject access, speech receipts, heartbeat and sleep wired. Internal idea admission and independent relationship projection not wired. |
| 4 | Partial | Actual RecollectionVisit cloned before proposal; only delivered rule path commits trial. Divergent output resets procedural state and retains actual history; input-only state seam, idle and persistence not finished. |
| 5 | Partial | Real loopback Ollama structured candidate, bounded request, circuit breaker. Only repair routes currently invoke model; authorized brain content withheld from model pending privacy policy. Qwen 2.5 500M direct inference and integrated request verified; candidate rejected and rules delivered instead (run 48218267310). SmolLM2 135M selected for next actual paired probe; results pending. |
| 6 | Partial | One local service and CLI, serialized turns, heartbeat; reciprocal ownership, idle initiative, silence and mode switching pending. |
| 7 | Partial | Reuse donor speech and ingress journals, SQLite session lease; integration journal now records prepared, presenting, acknowledged, committed and unknown; restore exact delivered history, refuse unresolved events. Quiesced checksummed backup and restore implemented; explicit reconciliation workflow and portable migration state pending. |
| 8 | Partial | CLI, installer and authenticated loopback browser with explicit DOM receipt implemented. Full multi-session host API, config, rate limits and clean installation evidence pending. |
| 9 | Partial | Unit controls, journal restart test and real donor smoke test; GitHub CI configured. Initial run 48217820346 Linux passed: 3 Casserole tests including actual offline turn and restart, 556 dialogue tests, 3 local Ipseity tests, 8 speech emission tests; Windows also passed. Follow-up journal/browser exact-head run 48217996987 passed both platforms. Latest backup fixture fix 49586c08 passed both platforms plus real Qwen provider smoke. |
| 10 | Not run | Qwen provider call verified but rejected; full generative contribution, 100 visitor, longitudinal, hardware and fault tests remain. |
| 11 | Blocked | No release qualification. |

Commands: python scripts/setup.py; python -m casserole doctor; python -m casserole chat --create --profile offline; python -m unittest discover -s tests -v. Run with CASSEROLE_REAL_DONORS=1 for offline donor test. Git clone from this execution container failed DNS resolution. GitHub connector reads and writes work; CI is the execution route. No test counts claimed. Next: verify CI, fix failures, implement safe subjective admission and transactional live social state, then finish host, persistence and whole-system tests. No donor repository changes.

First construction commit: a8b7c84921eeaa6747075b156fdda11d34fad6e5. Added host and journal in follow-up construction commit. Browser ACK means DOM insertion only; no human perception claim. Partial procedural restoration only; no auto replay of unknown delivery. Browser command: python -m casserole serve --state state --create; open the printed token-bearing loopback URL locally. Do not expose it externally.

Real Ollama CI gate added with explicitly selected qwen2.5:0.5b smoke model, model digest printed in logs. Passing the provider and repair-path call is not proof of accepted model-originated speech or USO. Backup/restore tests added; actual donor checkpoint restoration still needs integration evidence. First Linux evidence: https://github.com/Azimn/Pretorius-casserole/actions/runs/48217820346.

Owner requested first 135M test. CI now uses full precision smollm2:135m; paired real offline/hybrid experiment reports actual selected source and reply, not merely HTTP success. Baseline Qwen output was a rule repair, with model_failures=1. Probe is exploratory, not blinded or a longitudinal qualification. No fabricated model responses.
