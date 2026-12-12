---
title: "Overview"
updated: 2026-12-12
description: "The several ways to ask OpenAlex a question — web interface, REST URLs, OQL, CLI, and agents — and how each can be written as the same query object."
tags: ["reference"]
---
There are several ways to ask OpenAlex a question, each suited to a different kind of user: point-and-click on the website, a raw REST URL, the OpenAlex Query Language, the command line, or an AI agent. Pick whichever fits how you like to work.

Here's the key idea that ties them together: **every one of these surfaces can be translated to the same canonical query object — the OpenAlex Query Object, or OQO.** A click in the web interface, a `filter=` string in a URL, and a line of OQL all translate to the same OQO (the API echoes it back in `meta.x_query`), and they all run against the same engine. That means they're **equivalent in power**, up to the limits of each surface — the differences below are about ergonomics and reach, not about which one can "really" ask the question.

## The ways to query, compared

| Way | Best for | Tradeoffs |
|---|---|---|
| [**Web (basic)**](/access/website-basic/): point-and-click search and filters on the OpenAlex website | Non-technical users; quick one-off questions; browsing and exporting | Easiest to learn; a friendly subset — not every query shape is expressible |
| [**Web (advanced)**](/access/website-advanced/): the visual query builder | Complex filters without writing code; systematic reviews | More expressive than basic; covers the common shapes, not every valid query |
| [**URL**](/access/url/): traditional REST API parameters | Programmatic access; scripts; sharing a query as a link | Fast and well-documented; classic URL syntax can't express deep nesting or cross-field OR |
| [**OQL**](/access/oql/): the OpenAlex Query Language | Modeling complex queries — and sharing them in a form people can actually read | Most expressive by hand; a new syntax to learn |
| [**CLI**](/access/cli/): query from your terminal | Terminal workflows; automation; feeding your own tools | Scriptable and composable; requires the command line |
| [**AI agent connector**](/how-to/ai-assistants/): add OpenAlex to Claude and ask in plain language | Most everyday questions, if you use Claude; free to add, ChatGPT version coming soon | No syntax to learn; Claude shows the OQL it ran, so you can check or rerun it |
| [**Agents**](/access/agents/): tell your AI agent to use OpenAlex | Letting an agent do the whole job for you | No syntax to learn; best to verify consequential results yourself |

## Where to go next

- **[Website](/access/website-basic/)** — the no-code way. Start with [basic](/access/website-basic/) search and filters, and move to [advanced](/access/website-advanced/) when you need more.
- **[REST URLs](/access/url/)** — query by URL against `api.openalex.org`. The [API](/api/) tab documents the wire mechanics in full.
- **[OQL](/access/oql/)** — the OpenAlex Query Language, a readable way to express queries the classic URL syntax can't.
- **[CLI](/access/cli/)** — query from your terminal.
- **[AI agent connector](/how-to/ai-assistants/)**: in Claude, the easiest way. Add it free and ask in plain language.
- **[Agents](/access/agents/)** — hand the whole job to an AI agent.

For the underlying HTTP mechanics — endpoints, parameters, paging, and rate limits — see the [API](/api/) tab.
