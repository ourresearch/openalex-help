---
title: "Quickstart"
updated: 2026-12-12
subtitle: "Get real data out of OpenAlex in five minutes — on the website, through the API, or by asking Claude or another AI agent."
description: "Get real data out of OpenAlex in five minutes — on the website, through the API, or by asking Claude or another AI agent."
---
Let's get real data out of OpenAlex in about five minutes. We'll answer the same question three ways, moving up the power curve each time: on the website, through the API, and by handing the whole job to an AI agent.

Our question: **what are the most-cited recent papers about microplastics?**

## 1. On the website

1. Go to [openalex.org](https://openalex.org) and search **microplastics**.
2. Use the filters to narrow to works published since 2024.
3. Sort by citation count, and export your results to CSV when you're happy with them.

No code needed, and no account to search; exporting needs a free account (it takes a minute). For most one-off questions, this is all you need — see [exporting results](/how-to/integrations/#how-do-i-export-results-from-the-openalex-website) for the details.

## 2. Through the API

Everything the website can do, the [API](/api/) can do programmatically. The same question is one URL:

```
https://api.openalex.org/works?search.title_abstract_keywords=microplastics&filter=from_publication_date:2024-01-01&sort=cited_by_count:desc
```

`search.title_abstract_keywords` is the website's default search: titles, abstracts and [keywords](/api/searching/#keywords-in-search). Plain `search=` also looks in full text, so it finds more than twice as many works.

Paste that into your browser or `curl` it — you'll get JSON back, no key required (without a key, you share a small free budget with everyone on your network). From there it's all small, composable moves: change the `sort`, stack on another `filter`, or turn any query into counts with `group_by`:

```
https://api.openalex.org/works?search.title_abstract_keywords=microplastics&group_by=publication_year
```

One habit worth building early: **don't filter by names — [look up the entity's ID](/how-to/finding-openalex-ids/) first**, since names like "Smith" or "MIT" are ambiguous.

To go past casual use, you'll want a **free API key**: it raises your daily budget 10×. Sign up at [openalex.org](https://openalex.org), copy your key from **Settings → API key**, and send it with each request — as an `api_key` query parameter, or a bearer token (both work):

```bash
curl "https://api.openalex.org/works?search=microplastics&api_key=YOUR_API_KEY"
```

From here, see the [API reference](/api/), [Authentication](/api/authentication/), and the [Querying](/api/filtering/) reference.

## 3. Or just ask Claude

Here's the thing about steps 1 and 2: we didn't really need to learn the API, or even use the website. An AI assistant can do the whole job for us.

**If you use Claude, add the free [OpenAlex connector](/how-to/ai-assistants/)**: it takes about two minutes, from Claude's connector directory. Then just ask:

> Find the 25 most-cited papers about microplastics published since 2024, with title, year, journal, citations and DOI.

Claude runs the search in OpenAlex, shows you the papers, and gives you the exact query it used, so you can rerun it on the website or cite it. You never *need* the connector, but most of what you'd do with OpenAlex is easier this way. A ChatGPT version is coming soon.

**Any other agent** (ChatGPT, Gemini, Cursor, or whatever you use) can do the same job through the API:

> Using the OpenAlex API, find the 25 most-cited papers about microplastics published since 2024 and save them as a CSV with title, year, citations, and DOI.

Agents already know OpenAlex, and anything they're unsure of they can find right here at [help.openalex.org](https://help.openalex.org): the site is optimized for AI use.

**Your agent needs a key, and it can get one for you.** Agents make a lot of requests, so the keyless budget runs out fast. Tell a coding agent *"get me a free OpenAlex API key; my email is …"* and it [gets the key](/api/authentication/#getting-a-key-for-your-user) itself; you just click the link in the email we send you. Already have a key? Paste it into the chat instead. (If a key ever leaks, no big deal: rotate it in **Settings → API key**, which shuts off the old one within about two minutes.)

It's very unusual for agents to hallucinate results here, since the API is so well-structured — but for consequential queries, it's a good idea to check against the [website](https://openalex.org) yourself.

## Where next

<div class="access-grid">
  <a class="access-card" href="/how-to/">
    <span class="ac-title">Help</span>
    <span class="ac-body">Friendly answers to common questions — accounts, exports, fixing your profile.</span>
  </a>
  <a class="access-card" href="/tutorials/">
    <span class="ac-title">More tutorials</span>
    <span class="ac-body">Step-by-step walkthroughs of real research questions.</span>
  </a>
  <a class="access-card" href="/api/">
    <span class="ac-title">API docs</span>
    <span class="ac-body">Endpoints, filters, paging, and rate limits.</span>
  </a>
</div>

<style>
  .access-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(14rem, 1fr));
    gap: 0.9rem;
    margin: 1.25rem 0 1.5rem;
  }
  .access-card {
    display: block;
    background: var(--bg);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 0.9rem 1rem;
    color: inherit;
    box-shadow: 0 1px 2px rgb(0 0 0 / 0.04);
    transition: border-color 0.15s, box-shadow 0.15s;
  }
  .access-card:hover {
    border-color: var(--line-strong);
    box-shadow:
      0 2px 5px rgb(64 68 82 / 0.08),
      0 3px 9px rgb(64 68 82 / 0.08);
    text-decoration: none;
    color: inherit;
  }
  .ac-title {
    display: block;
    font-weight: 600;
    font-size: 0.93rem;
    margin-bottom: 0.2rem;
  }
  .ac-body {
    display: block;
    font-size: 0.85rem;
    color: var(--muted);
  }
</style>
