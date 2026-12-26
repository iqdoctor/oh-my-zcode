---
name: ralplan
description: Consensus planning stage for Planner -> Architect -> Critic handoff to execution
---

# Ralplan (Consensus Planning Alias)

Ralplan is the canonical consensus-planning stage used before execution, typically between `$deep-interview` and the authorized execution lane. It drives Planner, Architect, and Critic planning and records their review lifecycle with **RALPLAN-DR structured deliberation** (short mode by default, deliberate mode for high-risk work). Local lifecycle evidence is not host-issued security authority, but ordinary progression to execution must remain reachable after the execution-ready plan and sequential review evidence are durable; missing host provenance must not terminalize Ralplan or block cancel, clear, or recovery.

## Usage

```
$ralplan "task description"
```

Standalone advisory planning is explicitly opt-in:

```text
$ralplan --advisory "task description"
```

Advisory runs the same sequential Planner → Architect → Critic review lifecycle, binds the plan and both review artifacts to exact bytes and one tracked iteration, then returns to the caller with the workflow paused (`active:false`). It is a cooperative workflow pause, not a security fence or permission system. It never emits a permission allow/block decision, never completes a host consensus gate, never authorizes execution, and never suppresses unrelated behavior. Terminal state must carry explicit `false` values for the consensus gate, verification, and execution handoff rather than omitting them. A later concrete affirmative execution request may produce non-authoritative routing context, but it does not persist a permission, rewrite terminal evidence, or create an automatic handoff; quotations, code, examples, documentation, questions, negations, and vague approval remain negatives. `approved+proven` requires complete lifecycle digests plus post-write revalidation. Administrative abandonment is append-only and idempotent for prepared or committed journals, recording a separate event without rewriting the original closeout journal. Real enforcement requires an explicit host-issued, host-verified permission on a non-user-mintable surface; locally authored files, prompts, session fields, tracker records, and receipt-shaped evidence cannot substitute for it.

## Flags

- `--interactive`: Enables user prompts at key decision points (draft review in step 2 and final approval in step 6). Without this flag the workflow runs fully automated — Planner → Architect → Critic loop — and outputs the final plan without asking for confirmation.
- `--deliberate`: Forces deliberate mode for high-risk work. Adds pre-mortem (3 scenarios) and expanded test planning (unit/integration/e2e/observability). Without this flag, deliberate mode can still auto-enable when the request explicitly signals high risk (auth/security, migrations, destructive changes, production incidents, compliance/PII, public API breakage).
- `--advisory`: Standalone only. It cannot be combined with other workflows, execution flags, or unknown flags.

## Ontology-heavy review

For requirements semantics, taxonomy, prompt/spec design, policy distinctions, or category-risk architecture, cite the `architect` role agent's read-only review as advisory evidence. Its findings can inform the plan or follow-up evidence when explicitly used, but `$ralplan` records Architect→Critic lifecycle evidence plus quality-gate results, and advisory review is never a durable execution authorization.

## Usage with interactive mode

```
$ralplan --interactive "task description"
```

## Behavior

## Workflow Guidance Alignment

Use the shared workflow guidance pattern: outcome-first framing, concise visible updates for multi-step planning, local overrides for the active workflow branch, evidence-backed planning and validation expectations, explicit stop rules, right-sized implementation/PRD shape, and automatic continuation for safe reversible steps. Ask only for material, destructive, credentialed, external-production, or preference-dependent branches.

This skill runs its own consensus orchestration directly with the Agent tool; it does not delegate to an external consensus runtime.

The consensus workflow:
1. **Planner** creates an adaptive plan (right-sized to task scope; do not default to exactly five steps) and a compact **RALPLAN-DR summary** before review. Launch it as an Agent call with `subagent_type="planner"` (or author it on the current lane for lightweight standalone planning when the caller supplies no dedicated planner routing). The RALPLAN-DR summary includes:
   - Principles (3-5)
   - Decision Drivers (top 3)
   - Viable Options (>=2) with bounded pros/cons
   - If only one viable option remains, explicit invalidation rationale for alternatives
   - Deliberate mode only: pre-mortem (3 scenarios) + expanded test plan (unit/integration/e2e/observability)
   For each draft, identify the assigned responsibility explicitly: set `assignment_responsibility:"whole-plan"` only when that lane owns the full Ralplan plan. A role label or participation in Ralplan does not establish whole-plan responsibility. Bounded researcher, analyst, writer, and quality-gate assignments remain caller discretion. The initial whole-plan draft may use a fresh Planner lane; revisions to that same plan must continue the saved Planner lane when the host exposes a continuation mechanism, passing the current saved plan and the complete relevant structured Architect, Critic, and gate results, including prior verdicts/decisions and unresolved blockers. Preserve existing reports and artifact contents where available; do not require chain-of-thought or transcript retention. If the host cannot continue the saved lane, a replacement may be used with a specific `new_lane_reason` recorded in the draft entry of the planning receipt.
2. **User feedback** *(--interactive only)*: If `--interactive` is set, use the `AskUserQuestion` tool to present the draft plan **plus the Principles / Drivers / Options summary** before review (Proceed to review / Request changes / Skip review). Otherwise, automatically proceed to review.

3. **Architect** reviews for architectural soundness and must provide the strongest steelman antithesis, at least one real tradeoff tension, and (when possible) synthesis — **await completion before step 4**. Launch this as a subsequent Agent call with `subagent_type="architect"` and pass the full task statement, context snapshot, PRD/test-spec paths, and relevant prior findings; do not substitute an unvalidated reviewer identity or a short improvised reviewer prompt. In deliberate mode, Architect should explicitly flag principle violations.
4. **Critic** evaluates against quality criteria — run only after step 3 completes. Launch this as a subsequent Agent call with `subagent_type="critic"` with the full task statement, context snapshot, PRD/test-spec paths, and the completed Architect review; do not ask the Architect subagent to perform the Critic gate and do not substitute an unvalidated reviewer identity or a short improvised reviewer prompt. Critic must enforce principle-option consistency, fair alternatives, risk mitigation clarity, testable acceptance criteria, and concrete verification steps. In deliberate mode, Critic must reject missing/weak pre-mortem or expanded test plan.
   **Plan quality gates (after step 4):** If custom quality gates are configured for the ralplan stage in repository-level configuration, after the Critic review completes, run each configured gate as a separate Agent subagent call with the current plan, task/context, and the **full final reports** of the Architect and Critic lanes. Pass those reports verbatim and in full (persisted artifact paths plus full contents when available), not a paraphrase or bullet summary; a short orientation summary may accompany them but must never replace the primary reports. On re-review, pass the new iteration's complete lane reports together with the prior gate findings. Gates supplement rather than replace those sequential reviewers. Await results before progressing. **Gate lane reuse remains caller discretion** unless whole-plan responsibility was explicitly assigned to that gate lane; do not infer responsibility from the configured gate name or mere participation. Bounded gate assignments do not inherit the Planner continuity rule. Record each gate's skill, mode, verdict, summary, and evidence in the planning receipt (`ralplan_consensus_gate.qualityGateResults` stores the per-skill verdict and summary). **Gate verdicts:** `approve` completes normally; `reject` or `iterate` verdicts enter the revise loop (step 5) only for blocking gates. **Unavailable gates** (missing/unresolvable skill or reviewer, missing or failed executor, invalid review evidence) are recorded as visible warnings but do not block progression—neither blocking nor advisory unavailable gates require re-review or handoff delay.

5. **Re-review loop** (max 5 iterations): Any non-`APPROVE` Architect verdict (`ITERATE` or `REJECT`), non-`APPROVE` Critic verdict (`ITERATE` or `REJECT`), or a blocking quality gate with `REJECT` or `ITERATE` verdict MUST run the same full closed loop:
   a. Collect Architect, Critic (if available), and quality-gate feedback
   b. Revise the same saved plan with its assigned whole-plan Planner lane. Pass the current saved plan and complete relevant structured review/gate feedback, prior verdicts and decisions, and unresolved blockers. Do not retain or request chain-of-thought or transcripts. This rule follows whole-plan assignment responsibility, not mere participation in Ralplan; bounded researchers, analysts, writers, and quality gates remain caller discretion.
   c. Return to Architect review. **Lane reuse:** continue the prior Architect lane when the host exposes a continuation mechanism; otherwise spawn a fresh Agent call seeded with the prior Architect report and the revised plan, and record `new_lane_reason` (for example `continuation_unavailable` or `requirements_changed`) in the planning receipt. An unexplained same-role replacement should emit a visible non-blocking advisory naming the prior lane and `new_lane_reason`.
   d. Return to Critic evaluation. **Lane reuse:** apply the same rule to Critic: continue the prior Critic lane when continuation is available; otherwise spawn a replacement Critic and record `new_lane_reason` in the planning receipt. Keep the existing clean first Architect/Critic review and same-reviewer re-review lifecycle.
   e. Re-run the configured quality gates after Critic. Gate lane reuse remains caller discretion unless whole-plan responsibility was explicitly assigned to that gate lane; configured bounded gates do not inherit the Planner continuity rule. Repeat until Architect returns `APPROVE`, Critic returns `APPROVE`, and no blocking gates return `REJECT` or `ITERATE`, or 5 iterations are reached
   f. If 5 iterations are reached without Critic approval or unresolved blocking gate rejections/iterations, present the best version and unresolved blockers to the user without execution handoff
6. On Critic approval and no blocking quality gates returning `REJECT` or `ITERATE` (unavailable verdicts are recorded as warnings and never block), persist the execution-ready planning artifacts, sequential Architect→Critic evidence, and quality-gate receipt. In standalone interactive Ralplan, present the requested future execution lane. Record the execution handoff bound to the same review cycle.
7. Record `ralplan_execution_handoff` with `{authorized: true, reason, authorized_at, session_id, review_cycle, source: "user"}`. The handoff is local planning evidence of an explicitly authorized transition, not host-issued security authority.
8. Transition to the authorized execution lane after the durable plan, sequential approvals, and bound execution handoff exist. Do not implement directly inside Ralplan.

> **Important:** Steps 3 and 4 MUST run sequentially as role-specific Agent calls. Do NOT issue both agent calls in the same parallel batch. Always await the subsequent `Architect` result before invoking the subsequent `Critic`; their completed approvals establish local lifecycle evidence only and cannot satisfy the durable execution gate.

**Resume and continue rule:** When Ralplan is resumed with `latest_architect_verdict` set to `iterate` or `reject` and planning is incomplete, the next action is Planner revision (step 5b) followed by Architect review (step 5c), not a refusal or halt. This ensures that incomplete plans with non-APPROVE Architect feedback automatically proceed to revision and re-review.

## Quality Gate trio

For substantial content materials (teaching materials, long-form documents, specifications, structured knowledge artifacts — not just code plans), the baseline quality gate is a sequential trio run alongside or after the standard Architect→Critic loop:

1. **Architect** — structure and completeness of the material.
2. **Critic** — omissions, incorrect values, and verifiability against sources.
3. **Logic** — ontology and categories (agent `logic`, defined in this repository's `agents/logic.md`).

Run the trio strictly sequentially in that order, each as its own Agent call. Do NOT issue these agent calls in the same parallel batch; await each result before invoking the next reviewer. Pass each reviewer the full final reports of the previous lanes verbatim and in full, not a paraphrase. Trio findings enter the same re-review loop (step 5) with the same max-5 bound; record trio verdicts in the planning receipt alongside other gate results.

## Planning/Execution Boundary

`$ralplan` is a planning mode. While ralplan is active and no explicit execution handoff is active, implementation-focused write tools are out of scope. Ralplan may inspect the repository and may write only planning artifacts such as `context/`, `plans/`, `specs/`, and required state records.

The canonical flow is:

```
$ralplan -> local Architect→Critic lifecycle evidence -> bound execution handoff -> authorized execution lane
```

Before any execution lane begins, ralplan must emit terminal planning state (complete, paused, failed, or waiting for input) and the durable handoff record below. Do not continue from consensus planning into direct code edits in the same ralplan session.

## Durable Consensus Handoff Contract

Ralplan is not complete, skippable, or ready for execution merely because `plans/prd-*.md` and `plans/test-spec-*.md` exist. Those files are planning artifacts, not consensus evidence.

Before any execution handoff, persist a durable handoff record (in the planning receipt, for example `plans/ralplan-receipt-<slug>.md` or a JSON sidecar) that distinguishes:

- `planning_artifacts`: PRD/test-spec paths.
- `ralplan_architect_review`: the completed Architect review with an approving verdict.
- `ralplan_critic_review`: the completed Critic review with an approving verdict, recorded only after the Architect review.
- `ralplan_execution_handoff`: persist `{authorized: true, reason: "<rationale>", authorized_at: "<ISO timestamp>", session_id: "<current session>", review_cycle: <matching lifecycle cycle>, source: "user"}`. The handoff records an explicit user-authorized transition; it is not a host security claim.
- `ralplan_consensus_gate.complete` records lifecycle completion after the sequential Architect and Critic approvals. It is not a host-security claim. Locally authored JSON/env/prompt/tracker/transcript/receipt-shaped evidence must never be described as host-issued authority.

If Architect is missing/blocked, keep the workflow in Architect review or report that blocker. If Architect returned `ITERATE` or `REJECT`, continue the re-review loop with Planner revision (step 5b). If Critic is missing/blocked/non-approving or a blocking quality gate returned `REJECT` or `ITERATE`, keep the workflow in re-review or report the max-iteration outcome. After both reviews approve and no blocking quality gates return `REJECT` or `ITERATE` (unavailable verdicts are recorded as visible warnings and do not block), execution begins only when the matching `ralplan_execution_handoff` is durable. Existing plan/test-spec files alone are never permission to skip Ralplan or execute.

This skill owns the consensus sequence and handoff contract above. `$plan` provides lightweight planning and plan review; it does not expose a consensus mode.

## Execution lane suggestions

When a bound `ralplan_execution_handoff` permits execution, record the requested lane explicitly in the handoff without claiming host-issued authority:

- Direct execution — `executor` subagents via the Agent tool, with `verifier` evidence, for ordinary implementation plans.
- Coordinated parallel lanes — a single coordinator with parallel Agent calls when the plan decomposes into independent workstreams; the coordinator owns verification and checkpoints.

Produce explicit role/staffing allocation, reasoning-by-lane guidance, concrete launch hints, and verification responsibilities for any future receipt-authorized execution path.

## Pre-context Intake

Before consensus planning or execution handoff, ensure a grounded context snapshot exists:

1. Derive a task slug from the request.
2. Reuse the latest relevant snapshot in `context/{slug}-*.md` when available.
3. If none exists, create `context/{slug}-{timestamp}.md` (UTC `YYYYMMDDTHHMMSSZ`) with:
   - task statement
   - desired outcome
   - known facts/evidence
   - constraints
   - unknowns/open questions
   - likely codebase touchpoints
4. If ambiguity remains high, gather brownfield facts first with normal repository inspection (an `explore` subagent via the Agent tool). Then run `$deep-interview --quick <task>` before continuing.
5. If the plan depends on official docs, version-aware framework guidance, best practices, or external dependency behavior, use `$best-practice-research` as the bounded evidence wrapper and delegate `researcher` for the official/upstream lookup before finalizing the planning handoff so execution does not start from repo-local recall alone.
6. If a prior research-mission run exists, treat its approved artifact as evidence for the plan. Do not include research automation as a final architecture or runtime component unless the user explicitly requested ongoing research automation; otherwise synthesize the evidence into the `$ralplan` ADR, risks, and verification steps.

Do not hand off to execution modes until this intake is complete; if urgency forces progress, explicitly document the risk tradeoffs.

## Routing boundary

Ordinary scoped tasks stay in the direct execution lane. Explicit workflow requests follow their owning skill contracts; this card does not define a second activation table.
Once Ralplan is active, preserve the planning/execution and consensus handoff requirements above. A conversational “just do it” is not a substitute for the required review evidence.

## Scenario Examples

**Good:** The user says `continue` after the workflow already has a clear next step. Continue the current branch of work instead of restarting or re-asking the same question.

**Good:** The user changes only the output shape or downstream delivery step (for example `make a PR`). Preserve earlier non-conflicting workflow constraints and apply the update locally.

**Bad:** The user says `continue`, and the workflow restarts discovery or stops before the missing verification/evidence is gathered.

## Quality Gates

Custom quality gates can be configured for the ralplan Architect→Critic review stage at the repository level. Gate entries can be plain skill names (blocking mode) or reviewers with an explicit `mode` (`blocking|advisory`). These gates belong to Ralplan, not lightweight `$plan` modes. Run each gate as a separate Agent subagent call with the full prior lane reports, as described in step 4.

Task: {{ARGUMENTS}}
