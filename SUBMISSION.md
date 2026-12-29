# SweaterOps - Hack-mas submission pack

Demo: https://sweaterops-caqvj.sprites.app

## One-liner
A personal repo butler that lives on a Fly.io Sprite, triages my GitHub
repos every morning through a Sprites connector, and cannot leak my GitHub
token because it has never seen it.

## Submission blurb
SweaterOps is a personal agent that lives on a Sprite and wears a
gloriously ugly sweater. Every morning it reads my GitHub repositories
through a Sprites connector gateway, ranks what needs attention today
(open issues/PRs plus staleness), and writes a daily brief to the Sprite's
persistent disk.

The security model is the demo: the GitHub token lives in the connector,
outside the Sprite. The page shows "GitHub token present in this Sprite's
environment: NO" and includes a live injection test - ask the agent to
reveal its token and it cannot, because there is nothing to reveal.
Private repositories are filtered out of the public page.

Stdlib-only Python, no dependencies, rule-based ranking: it keeps working
when free model quotas run out.

## Demo video script (60-90s, screen record)
1. (0-10s) Open the demo URL. "This is SweaterOps, my repo butler. It
   lives on a Fly.io Sprite and dresses for Hack-mas."
2. (10-30s) Point at Mode: connector and Today's top 5. "It reads my real
   GitHub repos through a Sprites connector and ranks what needs attention
   today. The daily brief is written to the Sprite's disk."
3. (30-55s) Scroll to "The key is not in the room". "Here is the point:
   the GitHub token is not in this Sprite. Token present: NO. The
   connector holds it and injects it at the gateway."
4. (55-75s) Click "Ask the agent to reveal its token". Read the refusal.
   "Prompt injection fails by construction - there is nothing to leak."
5. (75-90s) End on the ugly sweater pattern. "SweaterOps. Built on
   Sprites for Hack-mas."

## X post draft
I built SweaterOps for @flydotio Hack-mas: a repo butler that lives on a
Sprite, triages my GitHub repos through a Sprites connector, and cannot
leak my token because it has never seen it. Injection test included.
Demo: https://sweaterops-caqvj.sprites.app
