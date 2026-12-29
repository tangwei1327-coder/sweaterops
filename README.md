# SweaterOps

A personal repo butler that lives on a Fly.io Sprite and wears a gloriously
ugly sweater. Built for Fly.io Hack-mas 2026.

## What it does

- Reads your GitHub repositories through a **Sprites connector** and ranks
  what needs attention today (open issues/PRs + staleness).
- Writes a daily brief to the Sprite's persistent disk.
- Proves the connector security model live: the GitHub token never enters
  the Sprite, so a prompt-injection test asking the agent to reveal its
  token fails by construction - there is nothing to reveal.

## Run

Demo mode (labelled sample data, no credentials):

    python3 app.py

Connector mode, inside a Sprite:

    sprite-env connectors find github   # get gateway_base_url
    GITHUB_GATEWAY_BASE_URL=<gateway_base_url> python3 app.py

Stdlib only, no dependencies, no model subscription required: ranking is
rule-based so the agent keeps working when free model quotas run out.

## Submission blurb (draft)

SweaterOps is a personal agent that lives on a Sprite and triages my GitHub
repos every morning. It calls GitHub through a Sprites connector, so the
token stays outside the Sprite - the demo includes an injection test where
the agent is asked to leak its credential and cannot, because it has never
seen it. The interface is an unapologetic ugly-sweater pattern, because a
butler should dress for the season.
