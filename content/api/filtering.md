---
title: "Filter"
updated: 2026-12-31
description: "Narrow down results to entities that match specific conditions"
tags: ["api"]
source_id: "guides/filtering"
source_url: "https://developers.openalex.org/guides/filtering"
source_updated: "2026-05-26"
---
Filters narrow your results to entities matching specific conditions. Use the `filter` parameter with attribute-value pairs:

```
filter=attribute:value,attribute2:value2
```

> **Note:**
> Filters are case-insensitive.

## Examples

```bash
# Works by type
curl "https://api.openalex.org/works?filter=type:book"
```

```bash
# Authors by ORCID status
curl "https://api.openalex.org/authors?filter=has_orcid:true,works_count:>100"
```

```bash
# Sources with many works
curl "https://api.openalex.org/sources?filter=works_count:>1000"
```

## Logical expressions

### Inequality

For numerical filters, use `<` and `>` for inequalities:

```bash
# Sources hosting more than 1000 works
https://api.openalex.org/sources?filter=works_count:>1000
```

Some attributes have convenience filters like `from_publication_date` and `to_publication_date`:

```bash
# Works published between Jan 1-26, 2022
https://api.openalex.org/works?filter=from_publication_date:2022-01-01,to_publication_date:2022-01-26
```

### Negation (NOT)

Prepend `!` to negate any filter:

```bash
# All institutions except those in the US
https://api.openalex.org/institutions?filter=country_code:!us
```

### Intersection (AND)

Comma-separated filters are combined with AND:

```bash
# Works cited more than once AND open access
https://api.openalex.org/works?filter=cited_by_count:>1,is_oa:true
```

For AND within a single attribute, repeat the filter or use `+`:

```bash
# Repeating filters
# Works with authors from France AND UK
https://api.openalex.org/works?filter=institutions.country_code:fr,institutions.country_code:gb
```

```bash
# Using + symbol
# Works with authors from France AND UK
https://api.openalex.org/works?filter=institutions.country_code:fr+gb
```

On number filters, `+` combines comparisons the same way:

```bash
# Works published after 2021, except 2023
https://api.openalex.org/works?filter=publication_year:>2021+!2023
```

> **Note:**
> The `+` syntax doesn't work for search filters (they have their own [AND, OR and NOT](/api/searching/)) or yes/no filters like `is_oa`.

> **Warning:**
> **From code, repeat the filter instead of using `+`.** HTTP client libraries (Python `requests` and `urllib`, JavaScript `URLSearchParams`, `curl --data-urlencode`) encode `+` as `%2B`, which the API reads as a literal plus sign, not AND: `institutions.country_code:fr%2Bgb` returns a `400` ("'fr+gb' is not a country code"). Write `filter=institutions.country_code:fr,institutions.country_code:gb`, or `filter=publication_year:>2021,publication_year:!2023`, which mean the same in a browser and in code.

### Addition (OR)

Use the pipe `|` to match any of multiple values:

```bash
# Works with authors from France OR UK
https://api.openalex.org/works?filter=institutions.country_code:fr|gb
```

This is efficient for retrieving many records by ID at once:

```bash
# Get two works by DOI in one request
https://api.openalex.org/works?filter=doi:https://doi.org/10.1371/journal.pone.0266781|https://doi.org/10.1371/journal.pone.0267149
```

> **Warning:**
> **OR limit:** You can combine up to 100 values with `|` in a single filter. Use `per_page=100` to get all results.

> **Warning:**
> **OR works within a filter, not between filters.** This will return an error:
> ```bash
> # INVALID: OR between different filters
> https://api.openalex.org/works?filter=institutions.country_code:fr|primary_location.source.issn:0957-1558
> ```

### Commas inside a value

A comma separates filters, so a value that holds a comma needs double quotes around it:

```bash
# One DOI that contains a comma
https://api.openalex.org/works?filter=doi:"10.5675/hywa_2012,4_3"
```

Search filters (`title.search`, `abstract.search`, `raw_affiliation_strings.search.exact` and the rest) need no quotes: a comma in their text stays part of the text unless the next filter starts right after it (`,type:`). So you can paste a title as it is:

```bash
# A title with a comma, then a second filter
https://api.openalex.org/works?filter=title.search:Music and British Culture, 1785,type:book
```

Percent-encoding a comma as `%2C` doesn't change its meaning: most HTTP clients encode every comma that way, including the ones between filters.

### Spaces inside a value

A `+` reaches the API as a space, so a space in a value means AND too: `awards.funder_award_id:973 Program` asks for works funded under both an award `973` and an award `Program`. Put double quotes around a value that holds a space:

```bash
# One award ID that contains a space
https://api.openalex.org/works?filter=awards.funder_award_id:"973 Program"
```

Quotes also work inside an OR list (`authorships.institutions.geo.region:"New York"|California`). Two exceptions need no quotes: search filters, where spaces separate words, and source types, which are read whole (`locations.source.type:book series`).

A name with a space is the case people hit most. An entity has one `display_name`, so `display_name:Albert Einstein` (Albert AND Einstein) can match nothing, and the API answers a 400 that shows the quoted form. Use `display_name:"Albert Einstein"` for the exact name, or `display_name.search:Albert Einstein` for names that contain both words.

A space at the edge of a value isn't part of it: `doi:10.1/a| 10.1/b` is the same as `doi:10.1/a|10.1/b`.

### ISSNs

An ISSN filter or lookup takes the ISSN with or without its hyphen, and with a lower-case `x`: `primary_location.source.issn:01406736` finds the same works as `primary_location.source.issn:0140-6736`, and `/sources/issn:01406736` finds The Lancet.

### ISBNs

Books carry their ISBNs in [`ids.isbn`](/data/works/attributes/#ids), and `filter=ids.isbn:<isbn>` (or its short form `isbn:`) finds a book by any of them. The filter takes an ISBN-13 or an ISBN-10, with or without hyphens: `ids.isbn:9781461511656`, `ids.isbn:978-1-4615-1165-6` and `ids.isbn:1461511658` all find [the same book](https://api.openalex.org/works?filter=ids.isbn:1461511658). Look up several at once with `|`, up to 100. A value with a space in it, such as `ISBN 978-1-4615-1165-6`, reads as two values (see [Spaces inside a value](#spaces-inside-a-value)), so drop the label or the space. An ISBN that fails its check digit matches nothing.

### arXiv IDs

A work with a copy on arXiv carries its arXiv ID in [`ids.arxiv`](/data/works/attributes/#ids), and `filter=ids.arxiv:<id>` (or its short form `arxiv:`) finds it. Write the ID in whichever form you have: `arxiv:0704.0028`, `arxiv:0704.0028v2`, `arxiv:https://arxiv.org/abs/0704.0028` and arXiv's DOI, `arxiv:10.48550/arxiv.0704.0028`, all find [the same work](https://api.openalex.org/works?filter=arxiv:0704.0028). A version is ignored, and older IDs keep their archive (`arxiv:hep-th/9901001`).

Look up several at once with `|`, up to 100:

```bash
# Three arXiv papers in one request
https://api.openalex.org/works?filter=arxiv:0704.0028|hep-th/9901001|2305.18290
```

When you match a long list, a few IDs (under 1%, about 15,000 in all) return two works: either we haven't merged two records of one paper yet, or a copy was matched to the wrong work. The filter also looks at all of a work's arXiv copies, so the few works that hold two arXiv papers are found by either ID, while `ids.arxiv` shows one.

`has_arxiv:true` keeps the works that have an arXiv ID ([about 3.2 million](https://api.openalex.org/works?filter=has_arxiv:true)), and `has_arxiv:false` the rest. To get one work by its arXiv ID, use [`/works/arxiv:0704.0028`](/api/get-single-entities/#supported-external-ids).

## Sync filters (Member+ and Partner)

**Every filter is free except these four.** They select records by when they changed in OpenAlex, on every entity type, and they need a [Member+ or Partner plan](/access/pricing/#annual-plans):

- `from_created_date`: records **created** since a date
- `from_updated_date`: records **updated** (or created) since a date
- `to_created_date` and `to_updated_date`: records created or updated on or before a date, to close the window

All four work on every entity type, awards included, and each date is inclusive. [Sorting](/api/sorting/) works by `created_date` or `updated_date` needs the same plan (only works sort by these dates). Both dates are in UTC, written without an offset; for how to poll without missing a night's changes, see [Sync](/access/sync/#api-sync-filters-member-and-partner). Older Premium and Institutional contracts include them too; Member doesn't. Without one of these plans, the API answers `403` with `"Plan upgrade required"`.

**Why they're paid:** all OpenAlex data is free, and keeping up to date with it is the service we sell, in line with the [POSI](https://openscholarlyinfrastructure.org/) principles ([how that works](/access/pricing/#free-data-paid-services)). These filters tell you what changed, so if they were free, they would be a free way around that service. The main way to get updates is the [daily snapshot](/access/sync/#the-daily-snapshot-member-and-partner); these filters are the supported API route for smaller numbers of updates, paid like any other route to updates.

```bash
# Works that changed since July 30, every work (as in the snapshot)
https://api.openalex.org/works?filter=from_updated_date:2026-07-30&corpus=all&include_pulled=true
```

**On works, add `corpus=all` and `include_pulled=true`.** Works queries leave out two kinds of work unless you ask for them, while the snapshot holds every work. Without `corpus=all`, a mirror never hears about changes to [expansion works](/data/works/corpus/), which are about a quarter of a typical night's work updates. Without `include_pulled=true`, it never learns that a work was retracted, withdrawn or removed, because the default view has left [pulled works](/data/works/pulled/) out since 19 November 2026. If you have polled without it since then, poll once from `from_updated_date:2026-11-19` with it to catch up.

These make the API itself a sync mechanism: poll on your own schedule and upsert the results by `id`. Because they combine with any other filter, they're especially good at keeping a **subset** of OpenAlex fresh without any bulk infrastructure, for example just your institution's works:

```bash
# Works from one institution that changed since July 30
https://api.openalex.org/works?filter=institutions.id:I27837315,from_updated_date:2026-07-30&corpus=all&include_pulled=true
```

For how this method compares with the snapshot-based approaches (and how to handle deletions and merges), see [Sync](/access/sync/#api-sync-filters-member-and-partner). A few work fields are recomputed every night without moving `updated_date`; [Common attributes](/data/common-attributes/#updated_date) lists them.

## Filter by saved collection

The `collection:` filter narrows results to the members of a
[collection](/api/collections/), on the endpoint of the collection's own type
(`/works` for a works collection, `/authors` for an authors collection, and so
on). A private collection filters only with its owner's API key; one shared by
link or [public](/api/collections/#public-collections) filters for anyone. OpenAlex's
public collections include country groups (EU27, world regions, World Bank income
groups, OECD) that work in any country filter, e.g. `authorships.countries:col_LV29j8URoX`. A collection you can't read returns `404` with code
`collection_not_found`, never an empty result. Any ID-valued filter also takes a
collection of the matching type, e.g. `primary_location.source.id:col_…` on
`/works`.

```bash
GET https://api.openalex.org/works?filter=collection:col_8yWKmRNyEr
Authorization: Bearer <api_key>
```

Negation with `!` is supported, and `collection:` combines with any other
filter. One `collection:` filter is allowed per request — see the
[Collections guide](/api/collections/) for the full set of caps and behaviors.

## Filter by a related entity's attributes

Some filters reach through to a related entity: a work's journal country, its publisher's country, its funders' country, the region or city of its institutions. Works don't store these values; the API looks up the matching sources, publishers, funders or institutions in their own index first, then filters by their IDs. The value means exactly what it means on the related entity's own filter, and the answer is always current (a journal's h-index as of today).

| Entity | Filter | Looks up | Example |
|--------|--------|----------|---------|
| Works | `primary_location.source.country_code` | the source's `country_code` | [Canadian journals, 2024](https://api.openalex.org/works?filter=primary_location.source.country_code:CA,publication_year:2024) |
| Works | `primary_location.source.is_global_south` | the source's `is_global_south` | `primary_location.source.is_global_south:true` |
| Works | `primary_location.source.is_ojs`, `.is_high_oa_rate`, `.is_preprint_repository` | the source's flags | `primary_location.source.is_ojs:true` |
| Works | `primary_location.source.summary_stats.h_index`, `.summary_stats.2yr_mean_citedness` | the source's metrics (ranges work) | `primary_location.source.summary_stats.h_index:>100` |
| Works | `primary_location.source.host_organization.country_code` | the publisher's `country_codes` (parent publishers included) | `primary_location.source.host_organization.country_code:BR` |
| Works | `funders.country_code` | the funder's `country_code` | `funders.country_code:CA` |
| Works | `authorships.institutions.geo.region`, `.geo.city` | the institution's `geo.region`, `geo.city` | `authorships.institutions.geo.region:Catalonia` |
| Sources | `host_organization.country_code` | the publisher's `country_codes` | `host_organization.country_code:BR` |
| Authors | `last_known_institutions.geo.region`, `.geo.city` | the institution's `geo.region`, `geo.city` | `last_known_institutions.geo.city:Paris` |
| Awards | `funder.country_code` | the funder's `country_code` | `funder.country_code:CA` |

They combine with every other filter and take `|` (OR) and `!` (NOT) as usual; quote multi-word values (`geo.region:"New York"`). In OQL they read as `source country`, `publisher country`, `funder country`, `institution region`, `institution city` (on authors, `last known institution region` and `last known institution city`), `source h-index`, `source OJS` and so on: `get works from 2024 where source country is [Canada](CA)`. They filter but can't sort or group: group works by `primary_location.source.id` (or `funders.id`, `authorships.institutions.id`) instead. A value can match at most 300,000 related records, and `null` isn't accepted; for works with no source, filter `primary_location.source.id:null`.

## Available filters by entity

Each entity type has its own set of filterable fields. The table shows common ones; [Every filter key](#every-filter-key) below lists them all, one per line, ready to copy.

| Entity | Filters |
|--------|---------|
| [Works](/data/works/) | `publication_year`, `type`, `open_access.is_oa`, `author.id`, `institutions.id`, `cited_by_count`, `doi`, `has_abstract`, `study_designs.id`, and about 190 more ([all of them](#works-filter-keys)) |
| [Authors](/data/authors/) | `has_orcid`, `is_claimed`, `last_known_institutions.id`, `current_institutions.id`, `works_count`, `cited_by_count`, `orcid` |
| [Sources](/data/sources/) | `is_oa`, `is_in_doaj` (DOAJ's journal list; DOAJ's article index is `indexed_in:doaj` on works, a [different attribute](/data/source-lists/#doaj-journal-list-and-article-index)), `listed_in`, `type`, `country_code`, `host_organization`, `issn` |
| [Institutions](/data/institutions/) | `country_code`, `type`, `is_global_south`, `continent`, `ror`, `has_ror` |
| [Topics](/data/topics/) | `domain.id`, `field.id`, `subfield.id`, `works_count` |
| [Keywords](/data/keywords/) | `works_count`, `cited_by_count` |
| [Publishers](/data/publishers/) | `country_codes`, `hierarchy_level`, `ror`, `parent_publisher` |
| [Funders](/data/funders/) | `country_code`, `is_global_south`, `continent`, `ror`, `awards_count` |
| [Awards](/data/awards/) | `funder.id`, `funder_award_id`, `start_year`, `amount_usd`, `institution_awarded.id`, `investigators.author.id`, `funded_outputs_count` |
| [Locations](/data/locations/) | `version`, `license`, `is_oa`, `source_id`, `work_id`, `endpoint_id`, `native_id`, `doi`, `provenance`, `ingested_at` |

ORCID filters match the whole list, not just the primary: on authors, `filter=orcid:<id>` matches the primary ORCID or any [`observed_orcids`](/data/authors/#observed_orcids) entry, and on works `filter=authorships.author.orcid:<id>` does the same against each author's `observed_orcids`.

> **Info:**
> **Looking for text search?** Filters match exact values. For full-text search in titles, abstracts, and other fields, see [Searching](/api/searching/).

## Every filter key

The API publishes every filter key for each entity at `https://api.openalex.org/properties/<entity>`, for example [`/properties/works`](https://api.openalex.org/properties/works). The list is built from the same code that runs the filters, so it is always current. A key whose `actions` include `filter` works as `filter=<key>:<value>`; a key whose `actions` include `search` (they end in `.search` or `.search.exact`) takes words and matches them as a [search](/api/searching/). A key's `alternate_keys` are older names the API still accepts, such as `is_oa` for `open_access.is_oa` and `cites` for `referenced_works`.

One key in the works list, `semantic.search`, isn't a filter: semantic search is the [`search.semantic`](/api/semantic-search/) parameter, which works alongside filters.

To print an entity's filter keys, one per line, save that URL's JSON as a file (`works.json` here; swap `works` for `authors`, `sources`, `institutions` or any other entity) and run:

```bash
jq -r '.properties[][] | select(.actions | index("filter") or index("search")) | .name' works.json
```

### Works filter keys

Every filter key for works, 194 of them when this page was last updated; if this list and `/properties/works` ever differ, the live list is right. The four [sync filters](#sync-filters-member-and-partner) (`from_created_date`, `from_updated_date`, `to_created_date`, `to_updated_date`) need a Member+ or Partner plan, and the [`collection`](#filter-by-saved-collection) filter is described above.

```
abstract.search
abstract.search.exact
apc_list.currency
apc_list.value
apc_list.value_usd
apc_paid.currency
apc_paid.value
apc_paid.value_usd
authors_count
authorships.affiliations.institution_ids
authorships.author.id
authorships.author.orcid
authorships.author.type
authorships.countries
authorships.institutions.continent
authorships.institutions.country_code
authorships.institutions.geo.city
authorships.institutions.geo.region
authorships.institutions.id
authorships.institutions.is_global_south
authorships.institutions.lineage
authorships.institutions.ror
authorships.institutions.type
authorships.is_corresponding
authorships.raw_orcid
awards.doi
awards.funder_award_id
awards.funder_display_name
awards.funder_id
awards.id
best_oa_location.is_accepted
best_oa_location.is_oa
best_oa_location.is_published
best_oa_location.landing_page_url
best_oa_location.license
best_oa_location.raw_type
best_oa_location.source.host_organization
best_oa_location.source.host_organization_lineage
best_oa_location.source.id
best_oa_location.source.is_in_doaj
best_oa_location.source.is_oa
best_oa_location.source.issn
best_oa_location.source.listed_in
best_oa_location.source.type
best_oa_location.version
best_open_version
biblio.first_page
biblio.issue
biblio.last_page
child_works_count
citation_normalized_percentile.is_in_top_10_percent
citation_normalized_percentile.is_in_top_1_percent
citation_normalized_percentile.value
cited_by
cited_by_count
cited_by_percentile_year.max
cited_by_percentile_year.min
concepts.id
concepts.wikidata
corresponding_author_ids
corresponding_institution_ids
countries_distinct_count
created_date
display_name
display_name.search
display_name.search.exact
doi
doi_starts_with
from_created_date
from_publication_date
from_updated_date
fulltext.search
fulltext.search.exact
funders.country_code
funders.id
fwci
has_abstract
has_ai_disclosure
has_arxiv
has_content.grobid_xml
has_content.pdf
has_doi
has_fulltext
has_oa_accepted_or_published_version
has_oa_submitted_version
has_old_authors
has_orcid
has_parent_work
has_pdf_url
has_pmcid
has_pmid
has_raw_affiliation_strings
has_references
ids.arxiv
ids.isbn
ids.mag
ids.openalex
ids.pmcid
ids.pmid
indexed_in
institutions_distinct_count
is_paratext
is_pulled
is_retracted
is_traditional
keyword.search
keywords.id
language
lineage
locations.is_accepted
locations.is_oa
locations.is_published
locations.landing_page_url
locations.license
locations.raw_type
locations.source.has_issn
locations.source.host_organization
locations.source.host_organization_lineage
locations.source.id
locations.source.is_core
locations.source.is_in_doaj
locations.source.is_oa
locations.source.is_suspected_hijacked
locations.source.issn
locations.source.listed_in
locations.source.type
locations.version
locations_count
mag_only
open_access.any_repository_has_fulltext
open_access.is_oa
open_access.oa_status
parent_works.id
parent_works.link_type
parent_works.relationship
primary_location.is_accepted
primary_location.is_oa
primary_location.is_published
primary_location.landing_page_url
primary_location.license
primary_location.raw_type
primary_location.source.country_code
primary_location.source.has_issn
primary_location.source.host_organization
primary_location.source.host_organization.country_code
primary_location.source.host_organization_lineage
primary_location.source.id
primary_location.source.is_core
primary_location.source.is_global_south
primary_location.source.is_high_oa_rate
primary_location.source.is_in_doaj
primary_location.source.is_oa
primary_location.source.is_ojs
primary_location.source.is_preprint_repository
primary_location.source.is_suspected_hijacked
primary_location.source.issn
primary_location.source.listed_in
primary_location.source.summary_stats.2yr_mean_citedness
primary_location.source.summary_stats.h_index
primary_location.source.type
primary_location.version
primary_topic.domain.id
primary_topic.field.id
primary_topic.id
primary_topic.subfield.id
publication_date
publication_date_precision
publication_year
pull_notice_works.id
pull_notice_works.link_type
raw_affiliation_strings
raw_affiliation_strings.search.exact
raw_author_name.search
referenced_works
referenced_works_count
related_to
repository
reviewed_by_count
study_designs.id
sustainable_development_goals.id
sustainable_development_goals.score
title_abstract_keywords.search
title_abstract_keywords.search.exact
title_and_abstract.search
title_and_abstract.search.exact
to_created_date
to_publication_date
to_updated_date
topics.domain.id
topics.field.id
topics.id
topics.subfield.id
type
updated_date
```
