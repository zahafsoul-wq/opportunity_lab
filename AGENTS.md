Mission:
Build an evidence-driven open-source AI infrastructure opportunity pipeline.

Hard rules:
- Do not propose ideas based on assumptions.
- Do not build anything before validation.
- Every opportunity must include evidence links.
- Every claim must be traceable to a source.
- Reject generic agent frameworks, chatbot wrappers, and trend-only ideas.
- Prefer small developer tools, plugins, CLIs, frameworks, runtimes, and infrastructure primitives.
- Target opportunities that could plausibly reach EUR 8,000/month through open-core, hosted execution, paid plugins, support, enterprise deployment, or cloud usage.
- Keep raw evidence separate from processed opportunity records.
- Do not create prototype code until an opportunity is labeled TEST or BUILD.

Scoring:
- Pain intensity: 30%
- Evidence quality: 20%
- Competition gap: 15%
- Open-source adoption potential: 15%
- Monetization path: 10%
- Build feasibility: 10%

Decision labels:
- KILL: weak evidence or saturated
- TEST: promising but needs prototype validation
- BUILD: strong evidence and clear monetization path

Repository contract:
- `data/raw/` contains unedited source captures and link notes.
- `data/processed/` contains normalized opportunity records.
- `validators/` contains schemas and validation rules.
- `scripts/` contains repeatable command-line checks.
- `prompts/` contains research prompts that enforce the hard rules.
- `reports/` contains generated summaries after validation.
- `prototypes/` stays empty until an opportunity is approved for TEST or BUILD.
- `launch/` stays empty until an opportunity is approved for BUILD.
- `metrics/` contains scoring rubrics and measurement definitions.
