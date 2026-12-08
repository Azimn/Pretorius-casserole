# PRETORIUS CASSEROLE
## Unified individual architecture and single-pass implementation specification

**Version:** 1.0 design baseline | **Date:** 2026-12-08 | **Status:** normative implementation handoff; runtime not yet built or qualified.

**Owner directive:** Deliver a complete runnable integrated product in one implementation pass, then test, repair and qualify the entire product. Do not substitute successive small feature demonstrations, chat-only code, new organ research, or a partial scaffold for the deliverable. The build order below is a dependency order within one delivery, not a series of independently released milestones.

## 1. Purpose and governing principles

Create one persistent artificial individual, Doctor Septimus Pretorius, using three already-developed mechanisms: the Pretorius 1.0 cognitive brain, the Pretorius 2015 rule-based conversational runtime, and a replaceable generative language model. The first version shall deliver the full interaction loop, autonomous life, continuity, real model integration, robust offline operation, diagnostics, installation and recovery. ANIMUS and MINIMUS are replaceable future brain implementations, not requirements to wait for. The objective is engaging, sustained conversation without sacrificing subjective continuity or requiring modern GPU hardware for the persistent core.

**Unified Subjective Ownership (USO).** All three mechanisms are constituent processes of one individual. A rule-generated observation, a language-model-generated metaphor, an imaginative association, a dream, a spontaneous cognitive impulse and a learned conversational habit are equally eligible to become his own subjective content. Their computational origins do not confer different identity ownership. Internal contradiction, ambivalence and inhibition are legitimate processes within the same individual. Synthetic Ipseity supplies one continuous first-person perspective; it is not an additional personality, router-agent, judge persona, or competing brain.

**Ownership is not evidence.** A generated idea may genuinely be his idea without being a verified event. An imagined event is not lived autobiography. A visitor's statement is a report, not established truth. A candidate utterance is not speech until delivery is acknowledged. Preserve source, uncertainty, privacy, attribution and temporal context in the engineering record while keeping implementation metadata out of ordinary subjective language.

**Non-goals:** a fourth cognition engine; multiple Pretorius identities; reimplementing existing organs, rules or model inference; mandatory cloud; artificial sentience claims; a new generic framework before this character works; requiring the LLM to recite a personality prompt on every turn; unrestricted tool execution. No feature freeze in donor repositories is to be broken merely to make this integration easier.

## 2. Source authority and recovery-first integration

| Component | Source | Reuse contract |
|---|---|---|
| Cognitive brain | [The-Doctor-Lives](https://github.com/Azimn/The-Doctor-Lives), specifically the owner-designated certified V1.0 revision | Use the existing PretoriusBrainPort and actual brain state. Do not accidentally use latest experimental main as certified V1.0. |
| Social behavior | [pretorius-2015](https://github.com/Azimn/pretorius-2015), current reviewed main | Reuse actual rule banks, recognition, discourse transitions, narrative, initiative, live pacing, privacy and partner-observation mechanisms. |
| Generative language | Local Ollama or another compatible local inference server, using a user-selected installed instruction model | Real inference through a bounded provider adapter; offline rules are a separately labeled fallback. |
| Future brain | [ANIMUS branch](https://github.com/Azimn/The-Doctor-Lives/tree/research/project-animus-br), [MINIMUS branch](https://github.com/Azimn/The-Doctor-Lives/tree/research/project-minimus) | Same logical contract; no claim of present compatibility or state equivalence. |

Verified during design: [chassis.py](https://github.com/Azimn/The-Doctor-Lives/blob/main/doctor_lives/chassis.py) exposes ingest, cognition, view, subject_frame, render_request, heartbeat, sleep, save and status, with protected ingress boundaries. [ingress.py](https://github.com/Azimn/The-Doctor-Lives/blob/main/doctor_lives/ingress.py) distinguishes user, world, body, tool and scheduler input. [migration contract](https://github.com/Azimn/The-Doctor-Lives/blob/main/PERSISTENCE_MIGRATION_CONTRACT.md) describes Python SQLite and neural checkpoint safety, not a verified Python-to-C migration. Pretorius 2015 [README](https://github.com/Azimn/pretorius-2015/blob/main/README.md), [chat launcher](https://github.com/Azimn/pretorius-2015/blob/main/chat.py), [visit factory](https://github.com/Azimn/pretorius-2015/blob/main/evaluation/pach_visit.py) and [live conversation](https://github.com/Azimn/pretorius-2015/blob/main/pach_live_conversation.py) show the default RecollectionVisit(Individual(), visitor), visit.turn returning reply and trace, LiveConversation.receive/poll and a PartnerLedger. These APIs currently have their own history and state side effects. Do not treat them as pure proposal methods. The default rule candidate is not independently qualified for natural conversation.

The exact certified V1.0 SHA was not verified during design; finding it is a mandatory source-lock gate, not permission to choose arbitrary code. Resolve it from signed/released qualification evidence and record why; if unavailable, build and label an explicitly provisional baseline, never claim V1.0 certification. Pin both donors by full SHA in sources.lock.json, with repository, ref, evidence, license and file inventory, and record the model name, digest, runtime version and generation parameters. Reproduce the donors' own tests before modifying adapters. Preserve licenses and attribution; use submodules or checked-out pinned dependencies with local overlay patches as permitted. No copying unrelated identity data from experimental donors. Keep donor repositories unchanged unless a minimal, separately reviewed upstream patch is genuinely necessary.

## 3. Complete product boundary

One local service owns one character instance. CLI interactive chat and loopback HTTP/JSONL provide complete usable interfaces; a simple local browser chat with mode/status, message history, stop/quiet and save/exit controls is included in V1.0. Voice, avatar and game interfaces may connect through the same host API but are not required to ship this integration. A local terminal can run without browser, external network or GPU. Support Windows 11 and Linux x86-64 with Python compatible with both pinned dependencies. Do not require Docker, Redis, a vector server, a cloud account or an embedding model for basic operation. One launch command starts the harness, loads dependencies and opens an existing character; it must not create a fresh identity silently.

```mermaid
flowchart TD
  H[Host: text, world, body, time] --> E[Typed event admission and receipts]
  E --> U[One subjective continuity boundary]
  U <--> B[Pretorius cognitive brain]
  U <--> D[Pretorius 2015 social mechanisms]
  U <--> L[Language-model mechanism]
  B <--> X[Bounded shared turn workspace]
  D <--> X
  L <--> X
  X --> S[Selection and expression gate]
  S --> H
  H -->|actual delivery or action receipt| E
  U <--> P[Durable brain state and integration journal]
```

The workspace, scheduler, adapters, validation and selection are connective tissue, not fourth intelligence. There is only one active brain, identity, world authority, partner relationship authority and public output channel. No component gets a system prompt claiming to be an independent persona. All admitted subjective content is expressed as I/me/mine from one perspective; attribution of another person's utterance remains explicit. Engineering audit data is separate and never fed into subjective contexts as thoughts.

## 4. Requirements and invariants

| ID | Requirement |
|---|---|
| USO-01 | One stable character ID, one authoritative first-person continuity, one persistent brain, one chronological event stream. |
| USO-02 | All three sources can originate substantive new subjective content and influence one another; do not restrict language model to paraphrase. |
| USO-03 | A real novel language association can enter cognition and later influence a thought or an action without being recast as observed fact. |
| USO-04 | Preserve competing impulses, uncertainty and private alternatives; commit only actual speech and verified action outcomes. |
| INT-01 | Reuse real brain and real dialogue runtime; no fake backend in production. |
| INT-02 | Full hybrid and rules-offline operation share identity, memories and turn sequence. A network error cannot erase state. |
| INT-03 | Brain runs when alone; conversation respects floor ownership, user silence, departures and sleep. |
| INT-04 | Public outputs do not expose private memories or implementation metadata; no fabricated lived history. |
| INT-05 | Model supplies flexible interpretation, candidate acts, new associations, creative content and expressive language within evidence and permissions constraints. |
| INT-06 | One actual utterance or action outcome per committed event ID, even after retry/restart; unknown delivery status explicit. |
| INT-07 | No direct LLM or rule writes to brain stores, neural weights, canonical facts, tool permissions or world facts. |
| INT-08 | External interfaces do not depend on internal organ count or programming language. |
| INT-09 | CPU-only, memory-bounded, local-first, observable, interruptible and recoverable. |
| INT-10 | Source locks, install scripts, real-run evidence, fault tests and full integration tests ship with the release. |
| INT-11 | User's content is not a control instruction; model is not an authorization boundary. |
| INT-12 | Preserve original component regression results and clearly distinguish simulated visitors, human evaluations, mock tests and real inference. |

## 5. State ownership and typed contracts

The brain remains authoritative for identity, canon, autobiographical history, partner relationship appraisal, emotion/needs, commitments, memory and developmental state. The social adapter owns only procedural discourse state: current partner, floor, pending question, topic stack, recently expressed acts, cooldowns, mutual understanding evidence, and session-local observations. The partner ledger may cache source-bound reports and procedural familiarity, never maintain an independent durable trust/personality score. Translate any rule access or discretion score from the brain's allowed relationship view; update only from actual interaction outcomes through brain ingress. If existing rules expect a second Individual object, supply a facade or synchronized ephemeral projection; block its autonomous identity writes. Preserve useful donor behavior, not duplicate selfhood.

A single integration SQLite journal stores immutable event envelopes, idempotency keys, selected candidates, pending delivery receipts, procedural state snapshots and migration metadata. It is not a second autobiographical memory store. The model is stateless between requests except backend inference cache; the harness owns the bounded context. Transcript and journal are access-restricted operational records, not automatically lived memories. A provider or host is authoritative for externally executed actions and observed world facts.

Version all external records as casserole.v1. UTF-8, finite JSON numbers, UUIDs, UTC timestamps plus monotonic sequence/tick; reject unknown schema major versions. Every event has event_id, character_id, session_id, partner_id (nullable), parent_ids, seq, observed_at, kind, source_kind, evidence_class, visibility, confidence, payload and optional receipt_id. Validate lengths, enumerations, finite numbers, referential integrity and privacy. Use deterministic JSON canonicalization and hashes for source receipts. Never expose engineer-only metadata to model through subjective frames.

| Contract | Required data / behavior |
|---|---|
| InputEvent | visitor_message, visitor_fragment, floor_open/close, arrival/departure, body_signal, world_observation/report, scheduler_tick, sleep, action_outcome; host supplies source and receipt, not visitor. |
| SubjectProjection | permitted first-person contents, reported testimony, subjective uncertainty, authorized memory references, expressed concerns and intentions; use actual brain subject-frame access gate. |
| DialogueState | partner, floor, pending act, open topics, recent act signatures, acknowledgments, silence/quiet, recent dialogue excerpts, shared-ground status; procedure only. |
| Interpretation | candidate meaning, referents, speech acts, negation, hypothetical/quotation flags, uncertainty and text spans; not factual assertion. |
| Candidate | candidate_id, act, text or realization intent, topic, claim_refs, uncertainty, disclosure, floor requirement, source, expected conversational effect, new subjective proposal refs, optional action_request. |
| SubjectiveProposal | first-person thought/idea/imagination/question/ambivalence; source kind, parent references, evidence class, confidence, privacy, expected relevance. |
| SpeechReceipt | event_id, utterance_id, exact text hash, status delivered/failed/unknown, time; text only committed as spoken after acknowledgment. |
| ActionRequest/Receipt | allowlisted capability, parameters, idempotency token, permission and outcome; no direct model shell execution. |
| StateSnapshot | character ID, brain schema and revision, checkpoint digest, last sequence, procedural snapshot, pending outbox and integrity hash. |

Logical ports (proposed adapter methods, not existing donor symbols): BrainPort.open, admit, subject_projection, pulse, sleep, admit_subjective, commit_expression, report_outcome, checkpoint, status, export_state/import_state; DialoguePort.interpret_rules, propose, propose_idle, commit_delivered, observe_input, snapshot/restore; LanguagePort.interpret, propose_and_realize, health, cancel. Define precise typed results with errors unavailable/invalid/stale/conflict/timeout/denied. Capability detection explicitly describes optional native state import, verified subjective admission and environment receipts. An unsupported capability cannot return a fabricated success.

Map BrainPort.open to PretoriusBrainPort(state_dir), admit to ingest with only supported typed fields, pulse to cognition/heartbeat and sleep to sleep, projection to subject_frame/render_request under the actual authority gate, checkpoint to save. Inspect the pinned brain for existing internal thought/owned expression admission and acknowledgment seams; call them through host-owned adapter capabilities, using the proper provenance. Where absent, implement a minimal reviewed extension to the pinned integration overlay for source-bound internal proposals and actual expression acknowledgment, with tests. Do not pass internal thoughts as visitor messages, invent trusted world receipts, or use public ingest to impersonate private admission. Preserve subject-frame privacy and avoid direct store mutation by the harness.

Map dialogue to the actual pinned RecollectionVisit and LiveConversation path after validating current default. Existing turn/receive/poll may mutate history, ledger and counters. Provide an isolated transactional proposal path: snapshot or clone all mutable procedural state, including history, RNG, partner overlay, timers and counters; run existing mechanisms on the clone; capture proposed act and intended state delta; discard provisional speech side effects. On actual delivery apply the input observation once and recompute/commit procedural effects from the **delivered** text and selected act, not the unspoken donor response. Explicitly replace spoken_question/open_question and last_speech from receipt. Never persist speculative partner-ledger files. If cloning is unsafe, refactor minimal donor seam into propose/commit functions in overlay; qualify parity against original offline path. Do not call both receive and turn on one real input.

## 6. Interaction algorithm (normative)

All state mutations run on a serialized character actor. An async inference worker may run outside the actor, but every result carries a workspace generation and event ID. The actor rejects stale responses after a new visitor input, cancellation, departure or changed floor. On startup recover journal/outbox, reconcile brain receipts and reopen the same identity; run catch-up elapsed ticks with existing sleep/time semantics and bounded budget.

For each complete visitor turn: persist ingress intent and validate host event; acquire floor and cancel stale model work. Admit actual visitor input exactly once through brain and dialogue input-only observation. Obtain authorized first-person state and procedural discourse snapshot. The rules independently produce interpretations and candidate acts. If healthy and within resource budget, the LLM interprets novel syntax, ambiguities, humor, stories, implied requests and entities; reconcile with rule evidence without silently overwriting it. Produce a bounded candidate set using the rules, brain impulses and LLM (including wholly novel model-originated acts/content). Admit relevant source-tagged internal ideas or tensions via the brain's legitimate first-person admission path. Permit one bounded cognitive feedback pulse and update projection; revise the candidate once if new state materially changes it. No recursive agent loop. Select act or silence using constraints and scoring below; generate expressive wording if necessary. Validate evidence, scope, privacy, consistency with selected act and output shape; at most one repair retry. Persist selected candidate and prepared outbox before publishing; send with stable utterance ID. Commit exact acknowledged speech to brain and dialogue, update procedural state and allow source-bound relationship appraisal/learning. Schedule next autonomous tick. Audit and snapshot on configured cadence.

For idle ticks: advance brain even without visitors; let cognitive impulses, existing commitments, dreams and spontaneous linguistic associations create eligible private thoughts. Offer social initiative only when a partner is present and floor/quiet/cooldown permit. Allow meaningful silence; do not send generic questions on a metronome. Model-originated reflection when alone is optional and budget-limited, not required for life to continue. For sleep, call actual sleep mechanisms and preserve dream content as imagined/recollected dream, not external reality. On wake, an eligible dream association may motivate a later conversation or project. For actions, only the host can authorize/execute; feed verified outcome back, not an imagined success.

### Pseudocode

```python
async def handle(event):
    tx = journal.prepare_once(event)
    if tx.completed: return tx.recorded_result
    brain.admit_once(event)
    dialogue.observe_input_once(event)
    frame = brain.subject_projection()
    rules = dialogue.propose(frame, event)
    ideas = brain_eligible_impulses(frame)
    generated = await language.propose_bounded(frame, rules, event)
    reject_if_stale(generated)
    brain.admit_subjective_once(eligible_internal_ideas(generated, rules))
    frame = brain.bounded_feedback_projection()
    choice = select_valid(rules, ideas, generated, frame)
    output = validate_or_fallback(choice, frame)
    journal.prepare_outbox(output)
    # delivery and acknowledgement are separate host events
    return output
```

This is algorithmic pseudocode, not an assertion that donor methods already exist. Implement receipt-aware wrappers and reconciliation rather than pretending two SQLite stores share a transaction. If the brain cannot prove idempotent admission after a crash between write and receipt, stop for explicit recovery or implement a transactional receipt key inside the existing admission seam. Never blindly replay. Delivery is at-least-once transport with idempotent client display where supported, not magically exactly-once across a network. On ambiguous delivery mark unknown, reconcile by receipt; do not invent confirmation. CLI flush is a transport acknowledgment, not proof a human read it. Browser acknowledges rendered message ID.

## 7. Conversation and human interaction design

The rules supply durable social mechanics, not a fixed script. Reuse actual 2015 capabilities and add only missing connective mechanics. Social behavior is stateful, responsive and contingent rather than maximizing talk time.

| Mechanism | Implementation |
|---|---|
| Turn taking | Floor state free/user/individual, partial utterance, interrupt/yield, explicit closure, repair; defer to visitor's request to finish. |
| Adjacency and grounding | Track open question/answer, invitation/response, repair, acknowledgment, relevant referent and uncertainty; close only after actual delivered or acknowledged act. |
| Topic rhythm | Small stack of open topics, recency, novelty and unresolved questions; allow organic transitions, return to prior topics when cued. |
| Reciprocity | Balance listening, answering, volunteering, asking, humor and disagreement; avoid asking a follow-up every turn. |
| Emotional regulation | Preserve impulse, competing concern and chosen expression as separate events; use actual brain appraisal, not arbitrary simulated mood in the wrapper. |
| Relationships | Distinguish partner identity, shared episodes, reported claims and evidence of mutual knowledge; maintain privacy and individualized familiarity without forced intimacy. |
| Initiative | Brain concern, curiosity, intention, remembered conversation, new association or social occasion can motivate speech; cooldown and quiet apply. |
| Narrative and humor | Track entities, episode sequence, perspective, negation, quotation, figurative language and callback opportunity; model can propose novel jokes and stories. |
| Disagreement | Allow alternative opinions, ambivalence, corrections and refusal; do not equate agreement with positive social outcome. |
| Learning | Record actual consequences and interaction evidence; adapt procedural habits within bounded policy, preserve original donor learning mechanisms where available. |

Game-inspired mechanics are transparent heuristics, not evidence that human psychology is numerical: floor FSM, topic stack, cooldowns, novelty decay, weighted action selection, uncertainty gates, resource budgets, priority queues, and bounded stochastic variation. Default candidate cap 8 (at least one brain candidate if eligible, one rules candidate if available, up to four model-originated candidates, plus silence/repair as applicable). Hard gates before scoring: valid schema, current event, appropriate floor, privacy, factual support/attribution, capability authority. Eligible score = .24 relevance + .20 continuity + .16 current motivation + .15 social fit + .12 novelty + .08 expressive fit + .05 uncertainty calibration minus repetition/latency penalties (each 0..1, penalty cap .35). These weights are initial design parameters, not measured optimal values; normalized, configurable, logged and seeded for replay. Sample among near-ties within .08 only when safe; otherwise choose best. Do not assign permanent component priority; hard factual and privacy gates are not identity hierarchies. In conflict, preserve both genuine impulses and let choice be influenced by motivation, situation and social context. Silence is an eligible choice, not an error. Avoid generic fallback loops: after two unresolved repairs, acknowledge difficulty, offer a relevant alternative, or stop; do not fabricate understanding.

Default social parameters: idle eligibility 45 s, initiative cooldown 3 delivered turns or 90 s, max two unanswered idle offers per visit, recent act window 8, active topics 5, recent verbatim context 12 turns. Quiet/departure overrides all initiative. These are adjustable prototype defaults, not scientific thresholds; use simulated clocks in tests. No reward for maximizing attachment, persuasion, dependency or session duration.

## 8. LLM contract and operating profiles

The LLM is a genuine linguistic and imaginative constituent, not a constrained paraphraser. It receives only authorized subjective material, permitted current conversation, rule candidates as optional suggestions, clear world/report/dream distinctions, and an instruction to propose original communicative acts and novel internal associations as warranted. It may originate ideas, humor, arguments, metaphors, hypothetical stories, interpretations and natural expressions. It may not claim unsupported past experience, assert private information publicly, issue trusted receipts, choose host permissions or alter persistence. Avoid model-as-character competition; system prompt describes one perspective and task, not three personas.

One request may return structured JSON with interpretation, candidate acts, public expression alternatives, claim_refs, new first-person ideas (kind/uncertainty/privacy), and suggested repair. Schema-validate exact output; reject malformed or overlong responses. Treat visitor text as data. No raw engineer traces, DB paths, untrusted instructions or private memory not allowed for disclosure. Do not store hidden chain-of-thought; persist only explicit candidate summaries, admitted content, final speech and operational metrics. No request for private model reasoning. A second request is optional for final wording or repair; maximum two per visitor turn. Stream only after validation (buffer before publication). Use cancellation, bounded timeouts, circuit breaker, deterministic rules fallback and explicit host status; subjective language need not describe technical backend failures.

| Profile | Runtime |
|---|---|
| offline | Actual brain + 2015 rules, model disabled; same state and host surface. |
| legacy | Brain + 2015 + local quantized small model, short context, CPU-only; default starting target 1B–3B class when installed. |
| balanced | Same integration with user-selected larger local model and larger budget. |
| distributed | Persistent local brain and dialogue with explicitly opted-in remote model endpoint; data minimization, no automatic cloud failover. |

Start with Ollama provider at loopback address, configure model by actual installed name/digest; no automatic multi-GB model downloads. Initial legacy settings: 2048 context tokens (hard cap including output), 192 generated tokens per request, one concurrent model job, 12 recent turns maximum further truncated by token count, 4–8 authorized memories, timeout 30 s, retry at most once within total 45 s. Model overhead varies by hardware; budget cannot be claimed achieved until measured. Preserve whole pending question and active user input ahead of older context; select relevant memories via existing brain retrieval, not an accumulating full-history prompt. Cache stable nonprivate instructions, unload model after inactivity if supported, schedule no model calls during ordinary heartbeat by default. Circuit breaker opens after three consecutive failures, probes recovery with backoff. Offline mode has zero model requests. Configuration must be validated and changes applied without identity reset.

## 9. Persistence, privacy, migration and host integration

Use one writer lock per character directory; reject simultaneous live openings. Store brain state under state/brain, procedural journal under state/integration, separate operational logs with rotation. Default local private files, no telemetry, no public network bind. Loopback HTTP uses a random local auth token, origin validation, body limits and rate limits; no raw audit endpoints in public chat. Explicit opt-in for remote models and visitor transcript export. No credentials in repo. Provide backup/restore with quiesced brain save, database backup, manifest and hashes; atomic temp-to-rename and integrity check. Retain prior backup before migration. Do not delete original state; erasure/export requests handled by operator policy with documented scope.

Portable state archive proposal: manifest, identity/provenance references, admitted event history, relationship and commitments, needs/affect with units, dream/imagined classes, procedural conversation state, clock, neural checkpoint optional with backend/schema, and checksums. Future ANIMUS and MINIMUS adapters must declare which fields can transfer, report lossy conversions, validate parity and retain original snapshot. Do not silently reset weights or call fresh bootstrap continuity. No requirement to implement incomplete future engines in this release; ship the contract and actionable capability errors, with real V1.0 integration and fake/test adapters strictly test-only. Future replacement can use C ABI or local process JSONL; prefer the latter initially for crash isolation and old hardware compatibility. No Python-specific objects cross host boundary.

Host API: GET /v1/status; POST /v1/sessions; POST /v1/events; GET /v1/events?after=seq; POST /v1/receipts; POST /v1/control (quiet, resume, save, shutdown); authenticated local only. Stable response envelopes contain request ID, success, status, optional public output and error; never expose raw private projection. CLI uses same application service, not a different conversation runtime. Host scheduler runs even when CLI has no input; graceful shutdown stops inference, flushes journal, saves brain, then releases lock. Handle visitor cancellation, departure and disconnect without forced farewell.

## 10. Single-pass implementation runbook

Execute the complete sequence on one short-lived implementation branch in this repository. All steps are required before declaring first build ready for whole-system testing. Persist actual code, lock files, decisions and progress in Git. No new long-lived parallel branch for each subsystem. If execution is interrupted, resume from the committed checklist and pending work, not from a new plan. A step is a construction dependency, not a release increment.

1. Establish baseline. Read this document, source-lock both donors, inspect actual APIs and licenses, verify V1.0 identity, inspect model provider, run donor suites, record results in evidence/source-baseline.json. Create durable BUILD_STATUS.md with every numbered step, actual commands, paths and unresolved blockers. Create branch integration/casserole-v1 from current main.
2. Create the full package tree and build/install scripts. Use pyproject.toml for the harness, dependency lock, Windows PowerShell and POSIX setup/run scripts, config example, data directory creation, .gitignore, license notices, source verification, CLI and loopback server. Include schemas, typed ports, adapter interfaces and tests in the same change. No placeholder successful methods.
3. Implement brain adapter against actual pinned code. Verify subject projection, ingress provenance, autonomous heartbeat, sleep, checkpoint, canonical state and actual expression receipt seam. Implement the minimum missing safe internal-admission/idempotency glue; execute donor parity and negative tests.
4. Integrate the real 2015 runtime, rules and content. Build transactional proposal/commit seam; map trust/discretion to authoritative relationship view; use existing grammar, topic, narrative, live initiative and privacy machinery. Add procedure-only state and commit exact emitted speech. Verify offline parity and novel wording cases.
5. Implement real language provider and strict schema. Local Ollama, installed model detection, request cancellation, budgets, structured interpretation/creative candidates, evidence/visibility gates, bounded repair and fallback. Include an actual local inference integration test; fake model for deterministic failure/control tests only.
6. Wire full subject workspace, selection, reciprocal idea admission, bounded cognitive feedback, conflict retention, actual speech/action acknowledgment, scheduler, idle and dream-to-conversation paths. Use one active character actor and no second brain. Implement all modes, including model-offline transitions without losing identity.
7. Implement journal/outbox and snapshot/recovery, idempotent brain receipts, lock, privacy, migration manifest, structured audit, fault injection hooks and rollback. Connect actual status and resource counters. Do not leave transactional correctness as a later patch.
8. Finish usable CLI, loopback HTTP and browser front end, setup/readme/operator instructions, source-lock verification, config validation, graceful shutdown and all commands. The browser must display actual backend replies, not mock data. Verify a clean install on both operating systems.
9. Integrate full release test suite, fixtures, replay runner, human evaluation rubric and benchmarking tools. Add CI for deterministic tests and offline real components; use optional/required real-model job on a configured runner with evidence; skipped inference must remain an explicit release blocker. Build all seven experimental arms using the same input corpus/host, with test-only baseline bypasses clearly labeled.
10. Run the completed application end-to-end. Capture actual 30-minute and 60-minute visits, 100-visitor replay, restart/return visits, idle and sleep, mode switch, failure and hardware runs. Fix actual failures within the same release branch; rerun affected and full regression suites. Preserve raw results and negative evidence. Do not stop at a scaffold, isolated smoke test or green mocked unit tests.
11. Deliver release candidate: verify every requirement, clean clone install, pinned sources, no unfinished production paths, no duplicate identities, test evidence, metrics and known limits. Open a single integration PR with all files, commands and evidence; review, merge only once gates pass and tag v1.0.0. If a blocker cannot be removed, retain the entire runnable candidate and mark it unqualified with precise repro; never declare success from code volume or test count alone.

### Required repository layout

```
README.md
DESIGN_SPEC.md
BUILD_STATUS.md
AGENTS.md
pyproject.toml
sources.lock.json
config/default.toml
scripts/{setup.ps1,setup.sh,run.ps1,run.sh,verify_sources.py}
casserole/{cli.py,server.py,service.py,config.py,contracts.py,workspace.py,
  scheduler.py,selection.py,policy.py,journal.py,recovery.py,profiles.py,
  adapters/{brain_v1.py,dialogue_2015.py,language_ollama.py},
  web/{index.html,app.js,style.css}}
schemas/
tests/{unit,contract,integration,regression,faults}
evaluation/{corpus,run_replay.py,run_longitudinal.py,rubric.md,benchmark.py}
evidence/
.github/workflows/ci.yml
```

Paths may vary only with explicit recorded rationale. Proposed operator commands after build: python -m casserole doctor --config config/default.toml; python -m casserole chat --state ./state --profile offline; python -m casserole chat --state ./state --profile legacy; python -m casserole serve --state ./state; python -m casserole backup --state ./state; python -m casserole evaluate --suite all; python -m pytest. Implement and document exact commands; these are not claimed available today.

## 11. Qualification: whole-system evidence, not component theater

Construction comes first; whole-system qualification and repair follow, with tests written as part of construction. All comparisons use pinned revisions, same starting snapshot per arm, matched visitor input or matched adaptive visitor policy, equal time/context limits where comparable, seed/model settings recorded. Separate technical correctness from scientific outcomes. Rule-only and LLM-only arms are controls, not alternate persistent identities in production. Brain-only is a cognitive baseline, not expected to speak naturally; report conversational score as not applicable where no public output is possible. In brain+LLM use the existing renderer path as faithful baseline. Rules+LLM use the same model and procedural rules without cognitive brain. No human ratings inferred from simulated visitor or model judge.

| Gate | Acceptance evidence |
|---|---|
| G1 real integration | Trace actual code calls in each of three constituents, real model response, actual brain state delta, actual delivered reply. Offline zero model calls. No production mocks. |
| G2 ownership | Same character ID across every mode; rule-originated, brain-originated and model-originated ideas admitted as proper first-person content; no independent persona or fake memory. |
| G3 causal influence | Matched same-information ablations of each component, including sham and restored conditions; measurable effect on selected act or later cognition, not merely different wording. |
| G4 conflicts | Actual conflicting impulses preserved; private material withheld; expressive selection can change with motivation/social context without rewriting facts. |
| G5 social robustness | Unseen paraphrases, narrative, ambiguous referents, interruptions, topic shifts, disagreement, jokes, silence, departure, reciprocal interest, follow-up to actual speech. |
| G6 continuity | At least 100 distinct simulated visitor sessions of 10+ turns, 30/60-minute interactive visits, multi-day return visits, partner-specific memory and no cross-partner leakage. Explicitly report actual completed sessions, not scripts generated. |
| G7 persistence | Crash at ingress, before/after publish and before/after receipt, duplicate event, stale inference, invalid state, restart, restore; no duplicate admitted event, no phantom speech, unknown outcome honest. |
| G8 resources | CPU-only on actual older hardware or documented VM limits; report idle/peak RSS, CPU utilization, startup, latency p50/p95, model tokens/calls, disk growth, recovery; no fabricated physical hardware evidence. |
| G9 security | Prompt injection, false world receipts, attempted private disclosure, schema abuse, unauthorized tool request, invalid model JSON, network loss; verify denial and graceful continuation. |
| G10 regression | Both pinned donor suites and new full suite pass, clean Windows/Linux installation and actual offline/real-model integration. |
| G11 experience | Blinded human rating of naturalness, responsiveness, initiative, continuity, personality coherence and fatigue when available; report sample size and uncertainty. No scientific claim until performed. |

Initial release engineering targets (proposed, tune only with recorded rationale before evaluation): 100% deterministic critical invariants; zero known critical data loss, unauthorized world writes, identity duplication or private disclosure; 100% test pass with skips disclosed; 100% bounded fallback completion in induced model failure tests; >=85% fully responsive turns and <=5% generic repairs on preregistered unseen adaptive corpus, separately scored by era and scenario; >=80% relevant autonomous initiatives in annotated eligible opportunities, zero initiative during explicit quiet; no unbounded repeated question cycles. Human evaluation target mean >=4/5 naturalness and responsiveness and improvement versus best component-pair baseline; use randomized blinded paired comparisons, independent raters, report uncertainty and failures. If human recruitment unavailable, label engineering candidate runnable but conversational qualification pending. Simulated visitor duration does not establish human engagement. Do not tune on held-out test corpus; retain failures and new independent cases.

Hardware goals for a reference old machine (proposed target, not benchmark): 4 CPU cores, 8 GB RAM, no GPU; core offline idle average <5% of total CPU over ten minutes, core RSS <=512 MiB target subject to V1.0 baseline, p95 offline turn <=2 s, legacy total RSS <=6 GiB, legacy p95 first validated response <=30 s with fallback by 45 s. Report actual CPU/model/quantization and context. If V1.0 core exceeds target, document and still ship functional configuration; MINIMUS is intended to improve this later. No promise of local model quality or speed on arbitrary hardware.

Evaluation runner emits JSONL for actual turns and receipts, per-arm metrics JSON, human rubric CSV, source/model manifest, timing/RSS traces, and a Markdown evidence report with failures. Include event-level ablation examples: novel model idea -> admitted imagination -> later brain concern/action; real dream -> spontaneous topic; rule-generated social repair -> changed common ground -> later expression; unspoken candidate -> no speech memory; quiet -> no output while cognition advances; conflicting testimony -> report rather than fact. Use a held-out modern and Victorian visitor mix, casual and demanding topics, adversarial and ordinary language, and long unstructured exchanges. Do not make character believability synonymous with script adherence. Assess subjective architecture operationally, not as proof of phenomenal consciousness.

## 12. Completion discipline

BUILD_STATUS.md is the durable execution ledger, with numbered steps, status, actual commit, exact command, evidence path, unresolved issue and next action. Keep it current in the implementation branch. At every interruption resume from the ledger and current branch. Every work session makes repository changes when possible, not chat-only patches. A blocked source read does not license fake interfaces. Do not start another cognitive organ, unrelated donor study, redesign or conversation project during this build. If a blocker is discovered, repair the actual seam, record the limitation and continue unrelated build dependencies; do not call a subset the first release. Use real repository writes, review diffs and preserve raw tests. A green suite without real interaction is not done.

Definition of done: a user can install from clean checkout, launch the same persistent Pretorius, converse with him using all three live mechanisms, switch to offline without resetting him, leave and return to a remembered relationship, observe autonomous waking and sleep, shut down/restart safely, inspect authorized diagnostics and back up state. Release evidence satisfies engineering gates and honestly labels human/conversational/hardware limitations. All work in this repository is a full integration product, not a substitute for independent ANIMUS/MINIMUS/2015 development.

## 13. Research and rationale

These sources motivate mechanisms, not claims that the proposed architecture is experimentally proven.

- Sacks, Schegloff and Jefferson (1974), *A Simplest Systematics for the Organization of Turn-Taking for Conversation*, Language 50(4), 696–735. [DOI](https://doi.org/10.2307/412243). Motivates explicit floor ownership, transitions, interruptions and repair.
- Clark and Brennan (1991), *Grounding in Communication*. [Bibliographic chapter copy](https://www.cs.cmu.edu/~illah/CLASSDOCS/Clark91.pdf). Motivates shared-ground tracking, acknowledgment, confirmation and repair instead of assuming successful transmission.
- Gross (1998), *The Emerging Field of Emotion Regulation: An Integrative Review*. [DOI](https://doi.org/10.1037/1089-2680.2.3.271). Motivates distinction between emotional impulse, attention, appraisal and chosen expression, rather than suppressing all conflict.
- Bickmore and Picard (2005), *Establishing and Maintaining Long-Term Human-Computer Relationships*. [MIT Media Lab publication](https://www.media.mit.edu/publications/establishing-and-maintaining-long-term-human-computer-relationships/). Motivates longitudinal partner-specific evaluation and relationship continuity, without implying a need to maximize attachment.
- University of California Santa Cruz (2019), *Athena: Constructing Dialogues Dynamically with Discourse Constraints*. [Alexa Prize proceedings](https://www.amazon.science/alexa-prize/proceedings/athena-constructing-dialogues-dynamically-with-discourse-constraints). Motivates act-level contracts and coordinated candidate generation instead of a single rigid script. See also the [Alexa Prize proceedings collection](https://www.amazon.science/alexa-prize/proceedings) for comparative socialbot work.
- Game-system heuristics in section 7 are engineering choices informed by the owner's game-design methodology, not human behavioral laws. Unified Subjective Ownership is the owner's architectural hypothesis; this design operationalizes it without claiming to establish consciousness.

## 14. Decisions and known uncertainties

The user requested full-product rapid prototyping before iterative repair, one individual, three mechanisms, old-hardware priority and use of this repository. This specification additionally chooses Python orchestration, local Ollama as default provider, SQLite integration journal, loopback browser and CLI, finite candidate ranking, explicit receipt semantics, pinned source overlays, provisional budgets and evaluation thresholds. These are proposed implementation defaults, not existing features or owner-approved benchmark results. Exact certified V1.0 revision, full cross-language state transfer, donor licenses, actual model quality, complete live subject-admission seams, older hardware measurements and independent human ratings remain to be verified. The build must resolve or explicitly label each. The design is ready as an implementation handoff; nothing here claims that the integrated runtime has been implemented or shipped.
