---
name: status
description: List the parts in this print project and where each one is — spec, model, repaired, reviewed (verdict), print setup, sliced, quoted. Use when the user asks what parts there are or what is pending.
argument-hint: [slug]
---

# /status

Run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/status.sh" $ARGUMENTS` and show the
output. For one slug, also read its `review.md` Verdict and `spec.md` open
questions, and say the next command for it (`/design` answers pending →
answer them; reviewed → `/slice`; sliced → `/quote`). Nothing else: no agents.
