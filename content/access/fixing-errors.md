---
title: "Overview"
updated: 2026-12-28
description: "How to report errors in OpenAlex, fix them yourself, and get help — tickets, self-serve curation for authors and affiliations, and where support fits in."
tags: ["reference"]
---
OpenAlex is built by inference at enormous scale — [hundreds of millions of works](/data/how-its-built/), disambiguated authors, matched affiliations — and inference is sometimes wrong. This section is the reference on what to do when you find an error: how to report it, which errors you can fix yourself, and how to get help. (Here to fix something right now? Start from the task side: [Fixing Errors: Overview](/how-to/fixing-errors/).)

> [!claude]
> If the error is on your own author profile, ask Claude to fix it: *"Make my OpenAlex author profile accurate."* It claims, audits, proposes changes with evidence, and submits the curations. Set up once: [Using OpenAlex with an AI assistant](/how-to/ai-assistants/).

## What to do, by what's wrong

| What's wrong | What to do |
|---|---|
| A work (OA status, metadata, links, citations, duplicates, missing) | File a ticket — see [Works](/access/fixing-errors/works/) |
| A source or journal (metadata, OA classification, missing journal) | File a [ticket](https://openalex.org/contact) |
| Your author profile | Fix it yourself — see [Authors](/access/fixing-errors/authors/) |
| Author profiles across a whole institution | Ask us to run the [Profile Fixer](/access/fixing-errors/profile-fixer/) |
| Affiliation matching | Affiliation Editor (members) or ticket — see [Affiliations](/access/fixing-errors/affiliations/) |
| Institution metadata (name, hierarchy, ROR record) | Fix it at [ROR](https://ror.org/) — we sync from ROR |
| Anything else | File a [ticket](https://openalex.org/contact) — be specific, include URLs |

## How fixing errors works

There are two lanes:

**Ticket-based — the default, and it works for everything.** [File a ticket](https://openalex.org/contact) describing what's wrong. There are no forms and no special tools to learn: our AI agents read every report, turn it into a structured correction where they can, verify it against the evidence, and apply it — or escalate to a human when a report points at a bigger bug (say, a repository we're not harvesting). Verification matters because a report can be mistaken too: an article can look free to a reporter on a campus network only because their institution pays for it (see [Works](/access/fixing-errors/works/)).

**Self-serve — for the two highest-volume cases.** If it's *your author profile*, [claim it and fix it yourself](/access/fixing-errors/authors/). If it's *affiliation matching* and you're at a [member institution](/access/pricing/), use the [Affiliation Editor](/access/fixing-errors/affiliations/). Both are also fully drivable by [AI agents](/access/agents/) with just your API key — for affiliations, have your agent read the [AI curation guide](/access/fixing-errors/ai-curation-guide/) first.

One case doesn't belong to us at all: **institution metadata** — the institution's name, alternate names, parent/child hierarchy, or anything else on its ROR record. OpenAlex syncs institutions from [ROR](https://ror.org/), so the fix happens there; see [Affiliations](/access/fixing-errors/affiliations/) for details.

## Writing a good ticket

The difference between a fixable report and an unfixable one is specificity: say exactly which record is wrong (URL or ID), what's wrong with it, what the right value is, and link evidence.

A fixable ticket:

> The OA status on https://openalex.org/W2741809807 (DOI 10.7717/peerj.4375) says closed, but the article is free to read on the publisher's site: https://peerj.com/articles/4375. Please mark it open.

An unfixable one:

> There are lots of errors in your data about my university. Many papers are wrong or missing. Please fix your database.

The first names one record, one problem, and links proof — an agent can act on it in minutes. The second gives us nothing to check: no IDs, no examples, no way to tell which of several possible problems is meant.

## How support works

Support requests go through [openalex.org/contact](https://openalex.org/contact) (the **Report an Issue** button on this site's homepage goes there too). Every ticket is read and answered, usually within a day: our AI support agents answer most of them and hand policy questions and hard cases to a person on our team. Tickets are also a key input into what we prioritize and fix.

Other ways to get help:

- **Paid support.** Organizations that rely on OpenAlex can [subscribe to a plan](/access/pricing/); tickets from [Member+](/access/member-plus/) and [Partner](/access/partner/) plans get an answer within two business days.
- **The community.** The [OpenAlex Community group](https://groups.google.com/g/openalex-community) is where users help each other; the [OpenAlex User Group](https://groups.google.com/g/openalex-users) is where we post announcements.
- **AI agents.** This entire site is built to be read by agents ([llms.txt](/llms.txt), a Markdown twin of every page) — asking your agent is often the fastest way to an answer. See [Agents](/access/agents/).
