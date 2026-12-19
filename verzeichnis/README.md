# betteryields AI-Check: directory edition

Four skills that make AI answers checkable. This folder is the edition listed in
the Claude directory. It holds instructions only, no scripts.

| Skill | What it enforces |
|---|---|
| **ai-checker** | An answer about a document is checked against the document itself, quote by quote, with a verdict ACCEPTED, REJECTED or WARNING |
| **source-required** | No number without its source: every claim is marked as measured, judgement or unverified |
| **nothing-missed** | No document from memory: intake list from the conversation first, hand-over with a reference per item |
| **show-your-work** | Every hand-over names the exact object delivered, the check that ran on it and the full scale of the result |

The full edition, with the deterministic checker that writes the SHA-256 of every
input, is in the root of this repository:
https://github.com/betteryieldsgmbh/betteryields-ai-check

## Privacy

The skills are instructions for Claude. They collect no data, store nothing and
send nothing to any service. Documents are read only with Claude's own reading
tools in the conversation where the person shares them.

## Support

info@betteryields.ai, Betteryields GmbH, https://www.betteryields.ai

## License

MIT, see LICENSE.
