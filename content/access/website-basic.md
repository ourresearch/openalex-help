---
title: "Basic"
updated: 2026-12-12
description: "Point-and-click search and filters at openalex.org — the no-code way to query OpenAlex."
tags: ["reference"]
---
The basic search at [openalex.org](https://openalex.org) is the no-code way to query OpenAlex. Type what you're looking for, then narrow the results with the filters down the side — no syntax, and no account needed to search. Signed out, your searches draw on the free $0.10 a day shared by everyone on your network (about 40 website searches; see [Example costs](/access/example-costs/#what-common-activities-cost)); a free account gives you $1 a day of your own and lets you export.

## How it works

1. **Search.** Enter a term and OpenAlex searches the relevant fields for that entity. For works, the default searches titles, abstracts and [keywords](/api/searching/#keywords-in-search), and the top results are [reranked](/api/searching/#rerank) so the most relevant come first. The search box's menu switches to title only, title and abstract, or title, abstract, full text and keywords.
2. **Filter.** Use the filters alongside your results to narrow by things like year, work type, open-access status, or institution. Each filter you add narrows the set further.
3. **Facet.** Many filters double as facets: they show you the breakdown of your current results (how many are from each year, each country, and so on), so you can see the shape of your set as you refine it.
4. **Sort and export.** Reorder by citation count or date, then sign in (a free account) and [export what you find](/how-to/integrations/#how-do-i-export-results-from-the-openalex-website) to CSV.

For most one-off questions, this is all you need.

## When basic isn't enough

Basic mode is a **friendly subset** of everything OpenAlex can express. It covers the common cases cleanly, but not all query shapes are expressible here — deep nesting, OR across different fields, and other complex combinations don't fit the point-and-click model.

When you hit that ceiling, switch to the [advanced query builder](/access/website-advanced/), which covers the fuller range.
