# Validators

Validation has two layers:

- `opportunity.schema.json` defines the required structure for processed opportunity records.
- `scripts/validate_opportunities.py` checks schema validity, claim traceability, and weighted score math.

The validator skips `data/processed/opportunity-template.json` so the template can remain blank.
