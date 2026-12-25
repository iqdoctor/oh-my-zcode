---
name: plan
description: Lightweight planning with optional interview
---

<Purpose>
Plan creates concise, actionable work plans. Auto-detects interview vs direct, supports `--interview` for Socratic clarification and `--review` for evaluation.
</Purpose>

<Use_When>
- Planning before implementation — "plan this", "let's plan"
- Requirements are vague and need scoping — use `--interview`
- Reviewing an existing plan — `--review`
</Use_When>

<Do_Not_Use_When>
- Want direct execution — execute the scoped task directly
- Simple focused fix with obvious scope — skip planning
</Do_Not_Use_When>

<Execution_Policy>
- Auto-detect interview vs direct; `--interview` forces Socratic mode, `--direct` skips it
- Ask one question at a time; gather codebase facts first
- Use normal repository inspection for codebase facts; shell evidence only for explicit shell-native needs
- Plans must be evidence-backed: 80%+ claims cite file/line, 90%+ criteria testable
- Right-size steps to scope; save to `plans/`
</Execution_Policy>

<Steps>

### Mode Selection
| Mode | Trigger | Behavior |
|------|---------|----------|
| Interview | `--interview` or broad request | Socratic requirements gathering |
| Direct | `--direct` or detailed request | Generate plan immediately |
| Review | `--review` | Critic evaluation of existing plan |

### Interview (`--interview`)
1. Classify the request and gather discoverable codebase facts before asking a question
2. Ask one focused question for the remaining intent/preference gap through the available question surface (use the AskUserQuestion tool when structured options help; otherwise one concise plain-text question)
3. Build on answers; consult Analyst for hidden requirements (Agent tool, subagent_type `analyst`)
4. Create plan when user signals readiness

### Direct
1. Quick analysis (optional Analyst via the Agent tool)
2. Generate plan immediately
3. Optional Critic review if requested

### Review (`--review`)
1. Read plan from `plans/`
2. Evaluate via Critic; verdict APPROVED/REVISE/REJECT
3. Use a separate Critic reviewer when the current lane authored the plan; if independent review is unavailable, report that gap without claiming approval

### Output
Every plan includes: Requirements Summary, Acceptance Criteria (testable), Implementation Steps (with file refs, adaptive count), Risks/Mitigations, Verification. Saved to `plans/`.

Outcome-first framing: apply outcome-first framing, concise visible updates for multi-step planning. Local overrides for the active workflow branch apply via newer user task updates. If the user says `continue`, continue the current branch instead of restarting.

</Steps>

<Tool_Usage>
- Use normal repository inspection for codebase facts; spawn an `explore` subagent via the Agent tool when broad read-only fact gathering helps
- Use the AskUserQuestion tool for structured questions when available; otherwise ask one concise plain-text question and wait for the answer
- Use the Agent tool with the installed `planner`/`analyst`/`critic` subagent types when the selected planning step needs them; report an unavailable required reviewer instead of inventing a tool
</Tool_Usage>

<Escalation_And_Stop_Conditions>
- Stop interviewing when requirements are clear — do not over-interview
- Escalate on irreconcilable trade-offs requiring business decision
- "just do it" / "skip planning" → continue the authorized scoped task through direct execution, preserving any active workflow's gates
</Escalation_And_Stop_Conditions>

<Final_Checklist>
- [ ] Acceptance criteria testable (90%+ concrete)
- [ ] Claims cite file/line (80%+)
- [ ] Risks have mitigations, no vague terms
- [ ] Plan saved to `plans/`
</Final_Checklist>

<Advanced>
## Question Classification
| Type | Examples | Action |
|------|----------|--------|
| Codebase Fact | "Where is X?" | Explore first, do not ask |
| User Preference | "Priority?" | Ask through the available question surface above |
| Scope Decision | "Include Y?" | Ask user |

## Review Quality Criteria
| Criterion | Standard |
|-----------|----------|
| Clarity | 80%+ claims cite file/line |
| Testability | 90%+ criteria concrete |
| Verification | File refs exist |
</Advanced>

Task: {{ARGUMENTS}}
