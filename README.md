# oh-my-zcode

Порт набора ролей-субагентов и скиллов [oh-my-codex](https://github.com/) в ZCode. Только Markdown — без TypeScript и Rust обвязки: хост ZCode сам умеет вызывать субагентов и скиллы по имени, дефолтная модель для всех агентов — модель хоста по умолчанию (GLM-5.3-Flash), никаких переопределений модели в файлах нет.

## Состав

- `agents/` — 30 определений ролей (формат ZCode: YAML frontmatter `name`, `description`, `tools` + тело-системпромпт). Метаданные взяты из `src/agents/definitions.ts` oh-my-codex, тексты — из `prompts/*.md` с заменой OMX-специфики на эквиваленты ZCode (Agent/Skill/Read/Grep/Glob/Bash/Edit/Write).
- `oh-my-zcode/` — плагин: `.zcode-plugin/plugin.json` + `skills/<name>/SKILL.md` (9 переносимых скиллов: analyze, plan, ralplan, deep-interview, code-review, best-practice-research, design, ai-slop-cleaner, ultraqa).
- `tools/skilldiff.py` — утилита сверки двух каталогов (см. ниже).
- `marketplace.json` — локальный dev-маркетплейс для установки плагина.

Не портированы (обвязка, зависит от runtime oh-my-codex): CLI `omx`, hooks, tmux-team, MCP-серверы, hud/doctor/setup/notifications/cancel, worker, ultragoal/autopilot/performance-goal/autoresearch/visual-ralph, explore-harness, team-orchestrator, team-executor.

## Базовый Quality Gate — тройка

Для содержательных материалов и планов базовый гейт — три последовательные (не параллельные) read-only проверки:

1. **architect** — полнота модели, структура, связи.
2. **critic** — пропуски, неподтверждённые утверждения, проверяемость, scope; вердикт `[OKAY/REJECT]`.
3. **logic** — онтология до логики: определения, категорийные ошибки, модальность, скрытые допущения (текст взят из канонического репозитория [strato-space/greek-scholastic](https://github.com/strato-space/greek-scholastic), сектор greek-scholastic/SKILL.md).

Порядок строго `architect → critic → logic`, каждая следующая lane получает полный отчёт предыдущей (verbatim, не пересказ). Эталон последовательности — скилл `$ralplan`.

## Установка

### Агенты (по имени)

Скопируй каталог `agents/` в рабочее пространство или глобально:

```bash
mkdir -p ~/.zcode/agents
cp agents/*.md ~/.zcode/agents/
```

После перезапуска сессии роли доступны по имени в Agent-инструменте (`subagent_type: "architect"`, `"critic"`, `"logic"`, `"explore"`, `"planner"`, `"executor"`, ...).

### Плагин (скиллы по имени)

Plugin Marketplace → Add → Add Plugin Marketplace → указать корень этого репозитория (каталог с `marketplace.json`) → Personal → dev-oh-my-zcode-local → oh-my-zcode → Install. Скиллы вызываются по имени: `$analyze`, `$ralplan`, `$plan`, `$code-review` и т.д.

## Контракт лидера (из templates/AGENTS.md oh-my-codex)

- **«You are the conductor, not the performer»**: лидер не пишет сам планы/спеки/код/коммиты — он оркестрирует, интегрирует и несёт финальное суждение.
- **Silver Rule**: независимые review/critic lane стартуют на чистом контексте, никогда не форкают контекст лидера.
- **Маршрутизация специалистов**: границы компетенций не поглощаются молча — задача уходит профильной роли (research → researcher, выбор зависимости → dependency-expert, поиск по репо → explore, план → planner, план-проверка → critic).
- **Delegation**: по умолчанию соло-исполнение; `$plan` для лёгкого планирования; последовательный консенсус `$ralplan` для содержательных решений.
- **Verification**: «smallest validation that can prove it» — заявлять завершение только с подтверждением (verifier: PASS/FAIL/PARTIAL).
- Максимум 6 параллельных дочерних агентов; leaf-роли не спавнят внуков.

## Сверка с oh-my-codex (skilldiff)

Утилита сравнивает два каталога .md (агенты — по имени файла, скиллы — по имени каталога), подавляя «обновлённые» различия: имена моделей, уровни reasoning effort, версии, даты, абсолютные пути, имена рантаймов (omx/codex/zcode) и артефактные каталоги. Существенные различия — отсутствующие файлы и изменённые абзацы:

```bash
# агенты: промпты оригинала против порта
python3 -I tools/skilldiff.py ~/tools/oh-my-codex/prompts agents

# скиллы
python3 -I tools/skilldiff.py ~/tools/oh-my-codex/plugins/oh-my-codex/skills oh-my-zcode/skills
```

Код 0 — существенных различий нет (после нормализации), 1 — есть, 2 — ошибка использования. `--json` — машиночитаемый вывод, `--max N` — число показанных блоков на файл.

## Модель

Все агенты работают на модели хоста по умолчанию — **GLM-5.3-Flash**. Поле `model` в frontmatter агентов не задаётся намеренно («никаких настроек»); смена модели — задача конфигурации хоста, не репозитория.
