# Raw Evidence

Store unedited evidence captures, source notes, and links here.

Do not clean or score evidence in this folder. Processed opportunity records belong in `data/processed/`.

Raw collector output uses JSONL files with one record per line. Each record includes:

- `collected_at`
- `source`
- `source_kind`
- `query`
- `url`
- `raw`
- `collector`
- `extra`

Run collectors from the repository root:

```powershell
python scripts/collect_evidence.py --query "your evidence search query"
```
