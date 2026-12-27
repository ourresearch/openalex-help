---
title: "Using OpenAlex with an AI assistant"
updated: 2026-12-27
description: "Most of what you'd do with OpenAlex, an AI assistant can do for you. In Claude, the free OpenAlex connector makes it easiest: add it from Claude's connector directory in about two minutes. Without it, Claude calls the API itself and gets you a key by email when it needs one; other assistants work with your API key, and a ChatGPT connector is coming soon."
tags: ["search"]
synonyms: ["Claude", "Claude connector", "OpenAlex connector", "connectors directory", "ChatGPT", "MCP", "MCP server", "connector", "custom connector", "AI agent", "AI assistant", "chatbot", "LLM"]
card: "In Claude, add the free OpenAlex connector and just ask. Any other assistant works with your API key."
---
Most of what people do with OpenAlex, an AI assistant can do for you: find the most-cited papers on a topic, run a really thorough search, check a bibliography, profile an institution's output, clean up your own author profile. You ask in plain language. The assistant works out what to look up, runs the searches, and shows you the results with links and the exact query it used. You don't need to learn our query language or the API.

**In Claude, the easiest way is the OpenAlex connector.** It's free, it's listed in Claude's connector directory, and adding it takes about two minutes. You don't *need* it: Claude can call the API itself, and any assistant can use OpenAlex with an API key ([below](#without-the-connector)). But the connector makes everything easier. You sign in once instead of pasting a key, Claude gets purpose-built OpenAlex tools instead of working from the raw API, every answer comes back with the exact query it ran, and Claude can [fix your own author profile](/tutorials/fix-your-profile/) in conversation.

A ChatGPT version of the connector is coming soon; until then, see [ChatGPT](#chatgpt) below.

## Add OpenAlex to Claude

Do this once, on the web at [claude.ai](https://claude.ai). The desktop and phone apps pick it up automatically.

**1. Find OpenAlex in the directory.** Click **Customize** in the left sidebar, open the **Connectors** tab, and choose **Discover**. Search for **OpenAlex** and click it. Or go straight to its listing: [claude.ai/directory/openalex](https://claude.ai/directory/openalex).

![Claude's Customize page, Connectors tab, Discover view, with "OpenAlex" in the search box and the OpenAlex connector by OurResearch as the first result](/images/ai-assistants/claude-directory-search.png)

**2. Connect and sign in.** Click **Connect to Claude**. Claude first reminds you that OpenAlex is a *Community* connector, meaning Anthropic screened it automatically rather than reviewing it in depth; that's the standard label for connectors that Anthropic didn't build. Then a page opens at openalex.org headed **Connect to OpenAlex**. If you aren't signed in yet, enter your email address: OpenAlex sends you a login link (there's no password), and if you don't have an account it creates a free one. Click **Allow**, and you're back in Claude with OpenAlex connected.

**3. Use it in a chat.** Start a new chat, click the **+** button in the message box, open **Connectors**, and make sure the OpenAlex switch is on. From then on Claude uses OpenAlex whenever a question calls for it.

![The + menu in a Claude chat, showing the Connectors list with on/off switches](/images/ai-assistants/claude-chat-plus-menu.png)

**4. Stop it asking permission every time.** Claude asks before each tool the first time it uses one, which gets tiresome. Go back to **Customize → Connectors**, click **OpenAlex**, and next to **Read-only tools** choose **Always allow**. The two tools that can change your author profile keep asking, which is what you want.

![The OpenAlex connector's Tool permissions page, with the Read-only tools menu open on "Always allow"](/images/ai-assistants/claude-permissions.png)

A few things to know:

- **It's free on every Claude plan,** including the free one.
- **On a work or school Team or Enterprise plan,** an organization owner adds connectors for everyone, and then each person connects with their own OpenAlex account. If you see a **Request** button instead of **Connect to Claude**, click it and your owner gets the request.
- **In Claude Code,** run `claude mcp add --transport http openalex https://mcp.openalex.org/mcp`, then `/mcp` to sign in.
- **Already added OpenAlex by its address** (`https://mcp.openalex.org/mcp`) as a custom connector? It keeps working; there's nothing to change.

### Try it

The connector is at its best on questions that would take real work to turn into a search by hand. Try this one:

> Do a really thorough search for research on how microplastics affect human health. Open access papers only. How many are there, what are the most cited ones, and give me the query so I can rerun it.

Claude splits your topic into its parts (here, microplastics and human health) and writes the phrases and synonyms a careful searcher would use for each. Each part is searched over titles, abstracts and [keywords](/how-to/finding-papers-with-keywords/): a phrase that names an OpenAlex keyword also finds the papers tagged with it. Then Claude looks up the keywords that mean each part in other words and adds them. A paper counts if it matches every part. Claude tells you how many papers the search alone found and how many more the added keywords brought in; those extras are often papers in other languages, papers that word things differently, and papers with no abstract at all. It shows you a random sample so you can judge whether they're on topic, applies your filter (open access only), and lists the results with the most relevant first (the top 100 are [reranked](/api/searching/#rerank)).

Then it hands you the finished query in [OQL](/access/oql/), OpenAlex's query language. That query is yours: paste it into the OQL tab at [openalex.org](https://openalex.org) to see and export the full results, put it in a methods section, or refine it by hand.

Whenever an answer looks off, ask *"what query did you run?"* Every answer carries it. More ideas for what to ask are on the [connector reference](/access/connector/#what-you-can-ask).

## Without the connector

Every major assistant already knows how to use OpenAlex, and this help site is written so that assistants can read it.

**In Claude** (claude.ai or the Claude desktop app), just ask, and tell it where the docs are:

> Use the OpenAlex API (docs: https://help.openalex.org) to find some papers where Vincent Larivière had the Methodology role.

Claude reads the docs and calls the API itself, from its code tool. Most questions need no key at all. If one does, Claude asks for your email address, we email you a link, and you click it: that's the whole sign-up, and it unlocks $1 of free usage a day. Use a normal chat: incognito chats can't run code, so there Claude can only describe the query.

**Coding agents** (Claude Code, Codex, Cursor) work the same way. Ask your question and add *"get me a free OpenAlex API key; my email is …"*. Click the link in the email we send you, and you're set. Nothing to copy or paste. ([How it works](/api/authentication/#getting-a-key-for-your-user).)

**In other assistants, paste your key.** Sign in to the assistant first: logged out, ChatGPT can't open API links at all.

1. Sign in at [openalex.org](https://openalex.org) (a free account takes a minute; the login link arrives by email).
2. Open **Settings → API key** and click **Copy** (or **Show**, then select the key and copy it).
3. Start a chat and paste it in with your question, like this:

> My OpenAlex API key is `xxxxxxxx`. Using the OpenAlex API (the docs are at help.openalex.org), find the 25 most-cited papers about microplastics in drinking water since 2022 and list them with title, year, journal, citation count and DOI.

That's it. The assistant reads the documentation when it's unsure, calls the API, and answers. If it stalls, saying *"check help.openalex.org"* usually gets it going again. If a key ever leaks, rotate it in **Settings → API key**; the old one stops working within about two minutes.

## ChatGPT

A ChatGPT version of the OpenAlex connector is coming soon. Until then, [pasting your API key](#without-the-connector) works well in ChatGPT.

Here's the connector working in ChatGPT (two and a half minutes, no sound). We add OpenAlex by its address, sign in, and ask four questions: the most-cited papers on a topic, a check of three references (one of them made up), a profile of MIT's 2024 research, and a paper that doesn't exist.

<video controls preload="none" width="1280" height="720" poster="/videos/chatgpt-connector-demo.jpg" aria-label="Screen recording of the OpenAlex connector being added to ChatGPT and answering four questions">
  <source src="/videos/chatgpt-connector-demo.mp4" type="video/mp4">
  <a href="/videos/chatgpt-connector-demo.mp4">Watch the video</a>
</video>

If you're comfortable with developer settings and are on a Plus, Pro, Business or Enterprise plan, ChatGPT's **Developer mode** can connect to the same address as Claude (`https://mcp.openalex.org/mcp`, with sign-in). OpenAI labels the mode "elevated risk" and you have to pick OpenAlex in each chat (type `@OpenAlex`, as in the video), so we don't recommend it as the everyday route. We'll replace this section with real steps when the ChatGPT connector is out.

## What it costs

Nothing. The connector is free to add, and the OpenAlex account it signs in with is free. Both methods run on your account's own [daily API budget](/access/example-costs/): $1 of usage a day free, which covers hundreds of searches and is plenty for ordinary use. The connector [reranks](/api/searching/#rerank) its searches so the most relevant papers come first, which adds 10 credits to each search (20 instead of 10, so about 500 searches a day). When it runs low the connector says so in its answers; when it runs out, single-record lookups keep working and everything else resumes at your account's daily reset time, or right away if you [add prepaid usage or a plan](https://openalex.org/pricing). Claude and ChatGPT charge you for their own service as usual, not for OpenAlex.

## Fixing your own author profile

With the connector, say *"make my OpenAlex author profile accurate"* and attach your CV. Claude claims your profile if you haven't, finds the papers that are yours but missing, spots the ones that aren't yours, checks with you, and submits the corrections. The walkthrough is [Fix your profile with Claude](/tutorials/fix-your-profile/).

## When something goes wrong

- **Claude says it can't reach your OpenAlex account.** Under Customize → Connectors, disconnect OpenAlex and connect it again.
- **Claude asks you to sign in again.** Your session expired or you changed your API key. Sign in when prompted; nothing else changes.
- **The answer says your budget is used up.** Wait for your account's daily reset (your [usage page](https://openalex.org/settings/usage) shows the time), or [add usage](https://openalex.org/pricing).

More cases, the full list of tools, and what the connector can't do are on the [connector reference](/access/connector/).
