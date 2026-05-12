# Opportunity Synthesis Prompt

Use this prompt only after raw evidence has been collected.

```text
Convert the provided raw evidence into a structured opportunity record.

Rules:
- Do not invent facts.
- Every claim must cite one or more evidence URLs.
- If evidence is weak, assign KILL.
- If the idea is generic, trend-only, or a chatbot wrapper, assign KILL.
- Prefer narrow developer infrastructure opportunities.
- Do not recommend building unless the evidence supports TEST or BUILD.

Return:
- Opportunity title
- Target user
- Problem statement
- Evidence list
- Traceable claims
- Competitor gaps
- Monetization paths
- Scores from 0 to 10
- Weighted total
- Decision label
- Validation plan
- Kill criteria
- Next steps
```
