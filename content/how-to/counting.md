---
title: "Counting"
updated: 2026-12-12
description: "Recipes for counting questions: which journals publish most on a topic, totaling citations to a result set, checking a journal's coverage, and why two counts of the same thing can disagree."
tags: ["search"]
synonyms: ["count citations", "journal coverage", "is a journal in openalex", "counts by year", "top journals", "top journals on a topic", "which journals publish on", "where to publish"]
card: "Top journals on a topic, citation totals for any result set, coverage checks, and why two counts disagree."
---
Recipes for counting things in OpenAlex. For building the result set you're counting, see [Searching](/how-to/searching/); for the full querying story, start with [Querying](/access/querying/).

> [!claude]
> You can count and group in plain language: *"How many works on X per year since 2015?"* or *"Which journals carry the most papers on Y?"* Each answer includes the exact query it ran. Set up once: [Using OpenAlex with an AI assistant](/how-to/ai-assistants/).

## Which journals publish the most on a topic?

Split the topic's works by journal in [OQL](/access/oql/). Type this into the **OQL tab** on [openalex.org](https://openalex.org), or send it to the API ([this exact query](https://api.openalex.org/?oql=get+the+count+of+works+since+2020+about+kelp+by+journal)):

```
get the count of works since 2020 about kelp by journal
```

One row per journal, most works first: for kelp since 2020, *Frontiers in Marine Science* (155), *Journal of Applied Phycology* (124), *Journal of Phycology* (111). Each work counts once, under the journal of its primary location. Add numbers to compare the journals:

```
get the count and mean FWCI of works since 2020 about kelp by journal, highest mean FWCI first. Only journals with at least 20 works since 2020 about kelp.
get the count and percent open access of works since 2020 about kelp by journal
```

The first ranks the 22 journals with at least 20 kelp papers by [FWCI](/data/works/attributes/#fwci) (*Ecology* leads at 3.5); the `Only` sentence keeps a journal with one highly cited paper from topping the list. The second shows how much of each journal's kelp work is open access. More splits and numbers: [Tracking trends over time](/how-to/trends-over-time/), [the OQL guide](/access/oql/).

## How do I count all the citations to a set of results?

For any result set — whatever searches and filters you've applied — add the **citations sum** facet under **Stats** (click **"+"** next to *Stats* → *citations sum*). It shows the total citations received by every work in the set. Divide by the number of results for the average citations per work.

In [OQL](/access/oql/) (the OQL tab, the API, or Claude), ask for the sum: `get the sum of citations to works since 2020 about kelp`; add `by year` or `by author` to split it. In the API, add `cited_by_count_sum=true` to any works list and read `meta.cited_by_count_sum` ([example](https://api.openalex.org/works?filter=title_and_abstract.search:kelp,publication_year:>2019&cited_by_count_sum=true&per_page=1)).

## How do I check whether a journal's works are in OpenAlex?

Search for the journal by name and click it — that filters to works whose primary location is that journal, so you can browse its coverage. If the name doesn't turn it up, search by [ISSN](/data/sources/attributes/#issn) instead. Still nothing? [Get in touch](https://openalex.org/contact).

## Why do the counts-by-year numbers differ from what I see in the interface?

The `counts_by_year`, `works_count`, and `cited_by_count` numbers nested inside an entity (an author, institution, or source) are **precomputed** and refreshed regularly. Even fresh, they can trail a live works query by a few percent: MIT's `works_count` is about 3% below its works list with `corpus=all`, because the stored count leaves out [pieces of other works](/data/common-attributes/#works_count) (components and data-series files) that a `corpus=all` list includes. When the gap is bigger, it usually comes from one of these:

- **Institutions and publishers count only themselves.** An institution's `works_count` counts works tagged with that institution, not its units (labs, hospitals, merged predecessor records); a publisher's counts its own sources, not its imprints'. The website's works list for an institution or publisher includes those units, because it filters on `lineage` (`authorships.institutions.lineage`, `primary_location.source.host_organization_lineage`). For institutions, [`works_count_with_children_and_predecessors`](/data/institutions/#works_count_with_children_and_predecessors) is the count that matches that list (plus the expansion corpus).
- **Entity counts include the expansion corpus.** `works_count` counts works in all corpora except pieces of other works, while a works query counts only the core corpus unless you add [`corpus=all`](/data/works/corpus/) (which lists those pieces too, so it can read a little higher).
- **Topics count primary topics.** A topic's `works_count` counts works whose primary topic it is; filtering on `topics.id` also matches secondary topics.
- **Sources count primary locations.** A source's `works_count` counts works whose primary location is that source.

If you need an exact count, run a works search filtered by the entity (e.g. `openalex.org/works?filter=authorships.author.id:A5086928770`) instead of reading the nested number. Full explanation: [Counts by year](/data/common-attributes/#counts_by_year).
