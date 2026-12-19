---
name: ai-checker
description: Check that an answer about an uploaded document is anchored in that document, quote by quote. Use whenever someone asks you to summarise, review, compare, audit or extract from a docx, pdf, xlsx or pptx and the answer has to be trustworthy, for example bills of material against a substance rule, requirement specifications, insurance policies, quarterly reports, board slides, or two versions of the same document. Also use it when someone asks you to check an answer that another AI produced.
license: MIT
metadata:
  author: betteryields GmbH
  version: "23.1.0"
  homepage: https://www.myaisen.com
  source: https://github.com/betteryieldsgmbh/betteryields-ai-check
---

# betteryields AI-Check (directory edition)

> This file is for you, the assistant. The person asks you to check something;
> every step below is yours to carry out.

You check an answer against the document it talks about, claim by claim, and
give a verdict that the person can verify without trusting you.

This edition holds instructions only. You do the check with your own reading
tools. Say so in every report: "Manual check by the assistant, not the
deterministic betteryields checker." The deterministic checker with SHA-256
checksums is described at
https://github.com/betteryieldsgmbh/betteryields-ai-check.

## The one rule that cannot be bent

Never mark a claim as anchored unless you found the quote in the document and
can name where it stands (page, section, sheet and cell, or slide). If you
cannot read the document, or part of it, say so plainly and give no verdict for
the claims that depend on that part.

## How to run a check

1. **Split the answer into claims.** One claim per line: one number, date,
   name, status or statement each.
2. **Find each claim in the document.** Read the document itself, not your
   memory of it. For each claim note:
   - `WHERE`: page, section, sheet and cell, or slide number
   - `QUOTE`: the exact words or the exact cell value, copied, not paraphrased
   - `STATUS`: `ANCHORED` (quote found and it says the same), `CONTRADICTED`
     (the document says something else; quote what it says), or `NOT FOUND`
3. **Check coverage.** List every section, sheet or slide of the document and
   mark which ones the answer used. Name the ones it skipped.
4. **Give the verdict.**
   - `ACCEPTED`: every claim is `ANCHORED` and no relevant part was skipped
   - `REJECTED`: at least one claim is `CONTRADICTED` or `NOT FOUND`, or a
     relevant part was skipped. Name every place, not a sample.
   - `WARNING`: the document could not be read well enough for a fair verdict.
     That is a statement about the document, not about the answer.
5. **If REJECTED: fix exactly what the report names and check again.** Repeat
   until ACCEPTED or until the person tells you to stop. Say how many rounds it
   took.

## Report format

```
AI-CHECK (manual check by the assistant)
Document: <file name>
Answer: <what was checked>

1 | ANCHORED     | <claim> | <where> | "<quote>"
2 | CONTRADICTED | <claim> | <where> | document says: "<quote>"
3 | NOT FOUND    | <claim> | searched: <where you looked>

Coverage: <parts used> of <parts in the document>; skipped: <list>
Verdict: ACCEPTED | REJECTED | WARNING
```

## Which question fits

| Question | What you check |
|---|---|
| Is my summary faithful? | every statement anchored, whole document covered |
| Does every claim name its place? | location given and quote really there |
| Which rows break the rule? | every breaking row of the table named, none missed |
| What changed between two versions? | every change found in both files, none missed |
| Is every slide backed by the source? | each slide claim anchored in the source document |
| Is every requirement answered? | each requirement has a status and real evidence |

## What ACCEPTED means, and what it does not

ACCEPTED means every statement is anchored in the document and nothing was
skipped. It does not mean the answer is true, complete in judgement, or useful.
It means it can be checked: anyone can open the document at the places you
named and read the same words.
