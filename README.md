# oh-my-zcode

A port of the [oh-my-codex](https://github.com/) role-subagent set and skills to ZCode. Markdown only — no TypeScript or Rust harness: the ZCode host itself spawns subagents and invokes skills by name, and the default model for every agent is the host default model (GLM-5.3-Flash). No agent file sets a `model` override. Ported from oh-my-codex v0.28.0.

## Layout

- `oh-my-zcode/` — the plugin, self-contained: `.zcode-plugin/plugin.json`, `agents/` (30 role definitions), `skills/<name>/SKILL.md` (10 portable skills, including `prompt-compare`).
- `marketplace.json` — local dev marketplace for installing the plugin.
- `tools/skilldiff.py` — diff utility for checking the port against upstream (see below).

The 30 agents are 29 oh-my-codex roles (`prompts/*.md`, metadata from `src/agents/definitions.ts`) plus `logic`, taken from the canonical [strato-space/greek-scholastic](https://github.com/strato-space/greek-scholastic) repository (the greek-scholastic `SKILL.md` sector). Format: ZCode agent file — YAML frontmatter (`name`, `description`, `tools`) plus a system-prompt body. OMX-specific tool mentions are replaced with ZCode equivalents (Agent/Skill/Read/Grep/Glob/Bash/Edit/Write).

Not ported (oh-my-codex runtime harness, depends on its runtime): the `omx` CLI, hooks, tmux-team, MCP servers, hud/doctor/setup/notifications/cancel, worker, ultragoal/autopilot/performance-goal/autoresearch/visual-ralph, explore-harness, team-orchestrator, team-executor.

## Baseline quality gate — the trio

For substantive material and plans, the baseline gate is three sequential (not parallel) read-only checks:

1. **architect** — completeness of the model, structure, links.
2. **critic** — gaps, unverified claims, verifiability, scope; verdict `[OKAY/REJECT]`.
3. **logic** — ontology before logic: definitions, category mistakes, modality, hidden assumptions.

The order is strictly `architect → critic → logic`; each next lane receives the full report of the previous lane verbatim, not a paraphrase. The reference sequence is the `$ralplan` skill (RALPLAN-DR structured deliberation).

## Install

### Plugin (skills by name)

Plugin Marketplace → Add → Add Plugin Marketplace → point at the root of this repository (the directory containing `marketplace.json`) → Personal → dev-oh-my-zcode-local → oh-my-zcode → Install. Skills are namespaced by the plugin and invoked by name: `$analyze`, `$ralplan`, `$plan`, `$code-review`, etc.

### Agents (by name)

The plugin ships its own agents: `agents/` is declared in `oh-my-zcode/.zcode-plugin/plugin.json` as `"agents": "./agents"`, so the plugin is self-contained. If a ZCode build ignores the `agents` component of the plugin manifest, fall back to copying the definitions into the user agent directory:

```bash
mkdir -p ~/.zcode/agents
cp agents/*.md ~/.zcode/agents/
```

After a session restart, roles are addressable by name in the Agent tool (`subagent_type: "architect"`, `"critic"`, `"logic"`, `"explore"`, `"planner"`, `"executor"`, ...). This bare-name fallback is opt-in: the user runs the `cp` command manually.

## Conflict policy

- The plugin is namespaced: its skills are loaded by the ZCode loader as `oh-my-zcode:<name>`. If oh-my-codex is ever installed as a plugin, its skills load as `oh-my-codex:<name>`. Bare names do not collide within a single namespace.
- Installing oh-my-zcode neither requires nor touches an oh-my-codex installation: no agent or skill body writes to `~/.codex`, `~/.agents`, or `.omx/`, and nothing references oh-my-codex as a mandatory dependency.
- If both catalogs are ever added as marketplaces, the marketplace and plugin name prefixes differ (`dev-oh-my-zcode-local` / `oh-my-zcode` vs `oh-my-codex`), so their resources stay disambiguated.
- The bare-name agent fallback (`cp` into `~/.zcode/agents`) is performed only by the user's own explicit `cp` command. It installs ZCode copies from this repository and reads from, or writes to, no oh-my-codex directory.
- Historical omx mentions inside ported prompt texts are inert prose, not file operations. Currently exactly one such mention exists (`skills/ultraqa/SKILL.md`, an `OMX_ROOT`/`OMX_STATE_ROOT` environment-variable example).

## Leader contract (from oh-my-codex templates/AGENTS.md)

- **"You are the conductor, not the performer"**: the leader does not personally write plans, specs, code, or commits — it orchestrates lanes, integrates results, and owns the final judgment.
- **Silver Rule**: independent review/critic lanes start on a clean context and never fork the leader's context.
- **Specialist routing**: competency boundaries are not silently absorbed — the task goes to the profiled role (research → researcher, dependency choice → dependency-expert, repository search → explore, plan → planner, plan check → critic).
- **Delegation**: solo execution by default; `$plan` for lightweight planning; sequential `$ralplan` consensus for substantive decisions.
- **Subagent spawn discipline**: at most 6 parallel child agents; leaf lanes (e.g. `git-master`) are leaf-guard roles — they never spawn grandchildren and report missing specialist coverage upward as a recommended handoff.
- **Verification**: "smallest validation that can prove it" — claim completion only with evidence (verifier verdict: PASS/FAIL/PARTIAL).

## Prompt comparison (`skilldiff` / `$prompt-compare`)

The utility compares two `.md` catalogs (agents by filename, skills by directory name), suppressing "updated" churn: model names, reasoning-effort levels, versions, dates, absolute paths, runtime names (omx/codex/zcode), and artifact directories. Essential differences are missing files and changed paragraphs:

```bash
# agents: upstream prompts vs the port
python3 -I tools/skilldiff.py ~/tools/oh-my-codex/prompts agents

# skills
python3 -I tools/skilldiff.py ~/tools/oh-my-codex/plugins/oh-my-codex/skills skills
```

Use repeatable `--include` and `--exclude` options to focus on one or more relative paths or patterns. Patterns are relative to the supplied directory roots. For the skill commands above, use `analyze/SKILL.md`; when the directory roots include the repository root, `skills/analyze` and `skills/analyze/SKILL.md` also work. An unmatched `--include` is a usage error; the tool never widens the selection silently.

`$prompt-compare <source-dir> <target-dir>` adds a semantic summary and evidence-backed expected-benefit rationale. Textual differences are hypotheses about prompt quality, not proof of improved agent behavior. Draft PR publication is available only through the skill's explicit `--create-draft-pr` option, which targets both implementation repositories after both halves are ready.

Exit code 0 — no essential differences (after normalization), 1 — differences found, 2 — usage error. `--json` gives machine-readable output; `--max N` limits the blocks shown per file.

`skilldiff` currently exits 1 on both catalogs: those are the port's known deliberate adaptations (ZCode frontmatter, tool substitutions, added read-only notes on reviewers, removed `templates/AGENTS.md` references), not new upstream drift.

## Upstream drift (oh-my-codex v0.28.0 → v0.29.4, checked 2026-12-26)

The port was made against v0.28.0. A drift review against `dec` (= `origin/main`, `9b0b343d`, v0.29.4) found:

- `prompts/*.md` and `src/agents/definitions.ts`: **no changes** — the agent port stays current.
- `plugins/oh-my-codex/skills/`: no additions/removals. Two content changes: (a) `analyze/SKILL.md` gained a "preserve source-provided names and symbolic forms verbatim" item — already present verbatim in this port; (b) `code-review/SKILL.md` gained a recommendation to use `omx subagents output` (sha256-verified Codex rollout-log output) — **intentionally not ported**: it is oh-my-codex CLI-specific and this repository is markdown-only. The "full lane reports verbatim" contract in `$ralplan` already covers the equivalent guarantee host-independently.

Keep the local oh-my-codex checkout fresh (`git checkout dec && git pull`) and re-run `skilldiff` before any future re-port; treat new skilldiff deltas against this note as re-port candidates, decided one by one.

## Model

All agents run on the host default model — **GLM-5.3-Flash**. The `model` field is deliberately absent from agent frontmatter ("no settings"); changing the model is host configuration, not repository content.
