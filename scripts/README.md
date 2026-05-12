# Scripts

Use scripts in this folder for repeatable repository checks.

Current command:

```powershell
python scripts/validate_opportunities.py
```

## Raw Evidence Collection

Collect raw evidence snapshots without generating ideas:

```powershell
python scripts/collect_evidence.py --query "llm deployment pain" --limit 25
```

Collect from selected sources:

```powershell
python scripts/collect_evidence.py --query "vector database migration" --source github_issues --source hackernews --limit 10
```

Preview a run without network calls or writes:

```powershell
python scripts/collect_evidence.py --query "model serving latency" --dry-run
```

Supported sources:

- `reddit`
- `github_repositories`
- `github_issues`
- `hackernews`
- `npm`
- `pypi`
- `producthunt`
- `ai_infra_project_pages`

Optional environment variables:

- `GITHUB_TOKEN` increases GitHub API rate limits.
- `PRODUCT_HUNT_TOKEN` enables Product Hunt GraphQL collection. Without it, the collector writes a raw skipped record so the gap is traceable.

Raw snapshots are written as JSONL files in `data/raw/`.
