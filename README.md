# AI Opportunity Lab

An evidence-driven system for discovering and validating open-source AI infrastructure opportunities.

This repository does not contain business ideas yet. Its first purpose is to make sure future ideas are collected, scored, rejected, tested, and promoted using traceable evidence instead of assumptions.

## Operating Principles

- Evidence before ideas.
- Validation before prototypes.
- Traceable claims only.
- No generic agent frameworks, chatbot wrappers, or trend-only concepts.
- Prefer developer tools, plugins, CLIs, frameworks, runtimes, and infrastructure primitives.
- Target opportunities that could plausibly reach EUR 8,000/month.

## Repository Map

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | Agent instructions and repository contract. |
| `data/raw/` | Unedited evidence captures, source notes, and links. |
| `data/processed/` | Validated opportunity records in structured form. |
| `validators/` | JSON schemas and validation rules. |
| `scripts/` | Repeatable checks for records and repository hygiene. |
| `prompts/` | Research prompts for evidence gathering and synthesis. |
| `metrics/` | Scoring rubric and validation definitions. |
| `reports/` | Generated summaries and review outputs. |
| `prototypes/` | Empty until an opportunity is approved for TEST or BUILD. |
| `launch/` | Empty until an opportunity is approved for BUILD. |

## Workflow

1. Capture raw evidence in `data/raw/`.
2. Normalize evidence into an opportunity record using `data/processed/opportunity-template.json`.
3. Validate the record against `validators/opportunity.schema.json`.
4. Score the record with `metrics/scoring-rubric.md`.
5. Assign exactly one decision label: `KILL`, `TEST`, or `BUILD`.
6. Only create prototype work after a `TEST` or `BUILD` decision.

## Validation Command

Run all repository checks:

```powershell
python scripts/validate_opportunities.py
```

Validate one file:

```powershell
python scripts/validate_opportunities.py data/processed/example.json
```

The validator intentionally skips `data/processed/opportunity-template.json`.

## Raw Evidence Collection

Collect raw evidence only:

```powershell
python scripts/collect_evidence.py --query "llm deployment pain" --limit 25
```

This writes JSONL snapshots into `data/raw/`. It does not create opportunity records, assign scores, or generate business ideas.
