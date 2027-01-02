---
title: "Authorships"
updated: 2027-01-02
description: "The join between a work and its authors — the raw name each author printed, their position, whether they're corresponding, the institutions they listed, and the CRediT roles they played where stated — and what every attribute on an authorship object means."
tags: ["reference"]
entity:
  linksTo:
    - "works"
    - "authors"
    - "institutions"
---
An **authorship** is the join between a [work](/data/works/) and one of its [authors](/data/authors/): for a single author, it records their raw name as printed on the work, their position in the byline, whether they're the corresponding author, the institutions they listed, and the [CRediT roles](/data/contributor-roles/) they played, where stated. Authorships are a [component](/data/component/) entity — they don't get their own OpenAlex ID. Today they live inside a work object, one per author, in the [`authorships`](/data/works/attributes/#authorships) list: fetch a work such as [`api.openalex.org/works/W2741809807`](https://api.openalex.org/works/W2741809807) and read its `authorships` array to see them. A standalone authorships list endpoint (like the ones the other two components — [locations](/data/locations/) and [raw affiliation strings](/data/raw-affiliation-strings/) — already have) is on the way.

## About

An authorship starts with a work's **byline** — the author-and-affiliation block as it appears on the source record (Crossref, PubMed, ORCID, a repository, or a publisher website). OpenAlex preserves the raw text it received — the raw author name in [`raw_author_name`](#raw_author_name) and the raw affiliation text in [`raw_affiliation_strings`](#raw_affiliation_strings) — and then does two rounds of resolution on top of it.

### Resolving the author

The raw author name is fed into **author disambiguation** — the process that clusters the messy name strings across millions of works into real-world people and assigns each a stable author ID. That resolved person is what fills the dehydrated [`author`](#author) object. See [Disambiguation](/data/authors/disambiguation/) for how disambiguation weighs its signals, why it can split or merge, and how to correct it.

Not every authorship is on a profile. One that isn't has `author.id: null` and keeps its printed name; if it gets an ID later, the work's `updated_date` moves (see [`author`](#author)).

### Resolving the institutions

Each of the author's [`raw_affiliation_strings`](#raw_affiliation_strings) is matched to one or more ROR-backed [institutions](/data/institutions/). The mapping — which raw string produced which institution IDs — is preserved in [`affiliations`](#affiliations); the flattened, deduplicated institutions are mirrored into [`institutions`](#institutions) and their countries into [`countries`](#countries). See [raw affiliation strings](/data/raw-affiliation-strings/) for the parsing pipeline, its benchmarks, and its failure modes.

### How many authors a work shows

To keep lists fast, a work in a list of works (filter, search and sample results) shows only its **first 100 authorships**, in byline order; [`is_authors_truncated`](/data/works/attributes/#is_authors_truncated) says when a work has more. The single-work endpoint ([`/works/W1858542512`](https://api.openalex.org/works/W1858542512), ATLAS's 2012 Higgs boson paper with 2,932 authors) and the [snapshot](/access/snapshot/) show all of them, up to **5,000**: for the rare work with more than 5,000 authors, OpenAlex keeps the first 5,000 in byline order, and `authors_count` stops at 5,000 too.

Filters on authors, ORCIDs, institutions, countries and corresponding authors (`authorships.author.id`, `authorships.author.orcid`, `authorships.author.type`, `authorships.institutions.id`, `.lineage`, `.ror`, `.country_code`, `.type`, the `institutions.*` shortcuts, `authorships.countries` and `authorships.is_corresponding`) search every authorship a work keeps. Two still look at the first 100 only: `raw_affiliation_strings` and `raw_author_name.search`.

Exports from the website (CSV, RIS, Web of Science text, BibTeX) carry every author the single work shows, not the list's first 100.

Counts like [`countries_distinct_count`](/data/works/attributes/#countries_distinct_count) and [`institutions_distinct_count`](/data/works/attributes/#institutions_distinct_count) count every author, including any past the first 5,000.

## Attributes

This is the dictionary of every attribute on an **authorship** object, as it appears inside a work's [`authorships`](/data/works/attributes/#authorships) list. Authorships are a component entity, so they carry none of the [common attributes](/data/common-attributes/) (no `id`, `works_count`, etc.) — an authorship has no OpenAlex ID of its own.

### `author_position`
*String.* Where this author sits in the byline: `first`, `middle`, or `last`. Derived from byline order, so it tracks the printed sequence rather than any notion of credit or seniority. `null` on a translator OpenAlex added after the authors (see [contributor roles](/data/contributor-roles/#where-the-values-come-from)), so `first` and `last` stay with the authors.

### `author`
*Object.* The dehydrated [author](/data/authors/) this authorship resolved to: `id` (the OpenAlex author ID), `display_name`, `orcid` (the profile's primary ORCID, or null), `observed_orcids` (every ORCID trusted on the profile's works, as URLs, primary first; empty when there is none — the same list as the author's [`observed_orcids`](/data/authors/#observed_orcids)), and `type` (the kind of author in this one byline entry: `human`, `organization` or `software-agent`, or null when not stated; it can differ from the type on the author profile, which is set only when all of the profile's authorships agree; see [Author types](/data/author-types/)). This is the disambiguated person — follow the `id` to the full author object.

**`author.id` can be null.** An authorship that isn't on any author profile still has an `author` object, but its `id` is null. This happens for names that aren't people, for authorships taken off a profile that no other profile took, and for most authorships on works first added from 4 November to 19 December 2025 (see [Disambiguation](/data/authors/disambiguation/#special-author-ids)). `display_name` then holds the printed name, taken from [`raw_author_name`](#raw_author_name) and sometimes tidied (`"Carls, Claudia 1978-"` shows as `"Claudia Carls"`); `orcid` holds the ORCID the source printed, if any; and the authorship keeps its position, institutions and affiliations. The filter [`authorships.author.id:null`](https://api.openalex.org/works?filter=authorships.author.id:null) finds works with at least one such authorship, including a work whose unassigned author sits beside assigned co-authors, such as [W2009885045](https://api.openalex.org/works/W2009885045). Its negation, [`authorships.author.id:!null`](https://api.openalex.org/works?filter=authorships.author.id:!null), finds works in which every authorship has an author ID; a work with no authorships matches the negation, since it has no unassigned author. An authorship with no profile on an older work isn't re-matched automatically ([known failure modes](/data/authors/disambiguation/#known-failure-modes)).

**An ID assigned later moves `updated_date`.** An authorship can get an author ID later, for example when a [clean-up pass](/data/authors/disambiguation/#clean-up-passes-over-existing-profiles) or a [user correction](/data/curations/) puts the work on a profile. That is a change to the work, like any other change to its authorships, so the work's [`updated_date`](/data/common-attributes/#updated_date) moves and the work lands in a newer [snapshot partition](/access/sync/#what-a-release-is-how-partitions-work). A copy you keep current from new partitions, or with `from_updated_date`, picks the new ID up. The same holds when a work moves from one profile to another.

### `institutions`
*List.* The distinct [institutions](/data/institutions/) this author was affiliated with on this work, each dehydrated: `id`, `display_name`, `ror`, `country_code`, `type`, and `lineage` (the institution and all its ROR ancestors). A flattened view of what [`affiliations`](#affiliations) records per raw string. In a few cases there is no string to match and `affiliations` is empty, but the institution is still known: for example, a museum that is the author of its own [specimen records](/data/author-types/#how-organizations-are-found) is the institution on that authorship.

### `countries`
*List.* The distinct [country codes](/data/countries/) (ISO 3166-1 alpha-2) for this author's institutions, e.g. `["CA", "US"]`. Derived from the matched institutions, or assigned directly from the raw string's address when no institution matched. For a US address that names no country, the state at its end gives US (with a ZIP code of that state, or for a city other addresses print with that state).

### `is_corresponding`
*Boolean.* True if this author is marked as a corresponding author on the work. Corresponding authors are also collected at the work level in [`corresponding_author_ids`](/data/works/attributes/#corresponding_author_ids).

### `contributor_roles`
*List.* The [contributor roles](/data/contributor-roles/) this person played on the work, each with `id` and `display_name`: CRediT roles as stated for that author (Crossref deposits, PubMed Central XML, or an "Author contributions" statement in CRediT's terms), `editor` for the editors of an edited book, or `translator` for a work's translators (both from Crossref), e.g. `[{"id": "https://openalex.org/contributor-roles/software", "display_name": "Software"}]`. Empty means no roles reached OpenAlex, not that the author had none; see [where roles come from](/data/contributor-roles/#where-the-values-come-from).

### `acted_on_behalf_of`
*List.* Who this author acted for on this work, when a source states it (W3C PROV's `actedOnBehalfOf`): each item has `id` and `display_name`. A human is an OpenAlex [author](/data/authors/) ID; an organization is an [institution](/data/institutions/) ID (one with a ROR ID); an organization without a ROR ID is its name alone, with `id` null, e.g. `{"id": null, "display_name": "Lab 3"}`. Empty for every authorship today. An empty list means none is recorded in OpenAlex, not that nobody is accountable for the work. See [Author types](/data/author-types/#who-an-agent-acted-for).

### `raw_author_name`
*String.* The author's name as it appeared on the source record, before disambiguation — e.g. `"Heather Piwowar"`. The unnormalized input to author resolution; the resolved person is in [`author`](#author). Personal details printed beside a name are left out: dates of birth and death (`"Doe, Jane, 1950-"` shows as `"Doe, Jane"`), and student, staff and national ID numbers. Events, organizations and terms of office keep their years.

### `raw_affiliation_strings`
*List.* The exact affiliation text this author printed, usually one string per affiliation, before institution matching — e.g. `["Impactstory, Sanford, NC, USA"]`. A source that joins several affiliations into one string gives one string here, kept as received. The raw input to institution disambiguation; see [raw affiliation strings](/data/raw-affiliation-strings/).

### `affiliations`
*List.* The mapping from each raw affiliation string to the institutions it matched. Each element is an object with `raw_affiliation_string` (one of the strings above) and `institution_ids` (the OpenAlex institution IDs that string resolved to). This preserves *which* printed string produced *which* institutions, information that the flattened [`institutions`](#institutions) list loses.

### `raw_orcid`
*String.* The ORCID iD as it arrived on the source record for this authorship, or null. The raw input behind the resolved [`author.orcid`](#author); present so you can see the asserted ORCID even when it differs from the disambiguated author's. Reported as deposited, right or wrong: a wrong one is corrected with the publisher, not in OpenAlex ([how](/how-to/fixing-authors/#a-paper-shows-the-wrong-orcid-for-me-can-i-fix-it)).

## In the API

There's no `/authorships` list endpoint yet — one is on the way, which will let you page over authorships directly the way you already can with [locations](/data/locations/) and [raw affiliation strings](/data/raw-affiliation-strings/). For now you reach authorships by selecting the [`authorships`](/data/works/attributes/#authorships) field on [works](/data/works/), where they appear inline on each work object.

You can still filter works by authorship attributes using **dotted filter keys** on the works endpoint — the sub-fields flatten into filterable columns:

- `authorships.author.id` — works by a given author
- `authorships.author.orcid` — works by a given ORCID; matches the author's primary ORCID or any entry of their `observed_orcids`
- `authorships.institutions.id` / `.ror` / `.country_code` / `.type` / `.lineage` — works affiliated with an institution (or its lineage, country, or type)
- `authorships.author.type`: works with an author of a given [type](/data/author-types/), e.g. `authorships.author.type:software-agent`; `authorships.author.type:!software-agent` keeps only works with no known AI authors (no author typed `software-agent`; untyped authors are not caught)
- `authorships.countries` — works with an author from a given country
- `authorships.institutions.continent` / `.is_global_south`: works with an author from a country on that [continent](/data/continents/), or in the Global South. Both roll up `authorships.countries`, not only matched institutions.
- `authorships.is_corresponding` — works filtered on corresponding-author status
- `authorships.affiliations.institution_ids` — works whose raw-string-to-institution mapping includes an institution

See [Filtering](/api/filtering/) for the full syntax and the [Works reference](/data/works/) for the complete list of authorship filter keys.
