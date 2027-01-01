---
name: prompt-compare
description: "Compare agent and skill prompts across repositories, summarize behavior-relevant changes, and draft evidence-backed improvement rationales."
---

# Prompt Compare

Compare two Markdown prompt catalogs in a stated direction. Produce a structural diff and a short explanation of what changed and why the target prompt may work better.

## Inputs

- Source catalog directory.
- Target catalog directory.
- Optional repeatable `--include` and `--exclude` path patterns.
- Optional `--create-draft-pr`, which is the only mode allowed to push branches and create draft PRs.

## Method

1. State source, target, direction, and selected paths.
2. Run `python3 -I tools/skilldiff.py <source> <target> --json` with each requested path selector passed as its own repeated option.
3. If an include pattern matches no Markdown path, report the selection error and stop. Do not silently widen the comparison.
4. Read only the changed prompt sections needed to explain the result. Compare instructions about task completion, self-checking, reflection, justified continuation, and stopping when no useful work remains.
5. Separate the report into observed changes, expected benefit, evidence, and risks. Cite exact file paths and changed text. State the expected benefit as a hypothesis; text comparison alone does not prove improved agent behavior.
6. Prepare concise PR title/body text from the same evidence when requested.

## Draft PR option

Only when the user explicitly invokes `--create-draft-pr`:

- Confirm both implementation repositories have their paired changes ready and their required checks passed.
- Push the prepared branch and create one GitHub draft PR in each implementation target.
- Keep oh-my-codex, OpenAI Codex, oh-my-claudecode, and oh-my-openagent read-only.
- Do not merge either PR or promote changes. Those require a separate explicit command.

Without this option, comparison and rationale remain local. Do not push or create a PR.

## Output

- Direction and selected paths.
- Machine-readable diff summary.
- Observed changes with file references.
- Expected benefit hypothesis with evidence.
- Risks or unresolved questions.
- Draft PR status only if the explicit option was supplied.

Task: {{ARGUMENTS}}
