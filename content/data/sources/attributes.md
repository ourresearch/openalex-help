---
title: "Attributes"
updated: 2026-12-31
description: "The canonical dictionary of every attribute on a source object — what each one means, where it comes from, and its quirks."
tags: ["reference"]
---
This is the canonical dictionary of every attribute on a **source** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`ids`](/data/common-attributes/#ids), [`display_name`](/data/common-attributes/#display_name), [`works_count`](/data/common-attributes/#works_count), [`cited_by_count`](/data/common-attributes/#cited_by_count), [`summary_stats`](/data/common-attributes/#summary_stats), [`counts_by_year`](/data/common-attributes/#counts_by_year), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/); source-specific notes on them are below. The filter/sort/group_by operations each field supports come from the [properties catalog](https://api.openalex.org/properties/sources).

## Attributes

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this source, e.g. `https://openalex.org/S137773608`. See [Common attributes](/data/common-attributes/#id).

### `ids`
*Object.* All known external identifiers for this source, as URIs where possible. Source-specific keys: `openalex`, `issn_l`, `issn` (a list), `mag` (see below), `wikidata`, `nlm` (a list of the journal's NLM IDs, the id PubMed and NLM's catalog use, e.g. `["2985213R"]` for The Lancet). A key with no value is present as `null`. Filter/sort on `ids.openalex` and `ids.mag`; filter on `ids.nlm` (`/sources?filter=ids.nlm:2985213R`).

A journal gets an NLM ID when one of its ISSNs matches the journal in [NLM's catalog](https://www.ncbi.nlm.nih.gov/nlmcatalog/) or in its PubMed records; if two of our sources carry that ISSN, the ID goes to the one holding most of the journal's PubMed articles. An NLM ID is never on two sources. NLM gives a journal a new ID when it changes title, so a source can carry several, most PubMed articles first (JAMA: `7501160`, `7507176`). About 35,000 sources have one.

`mag` holds the source's own OpenAlex number without the `S`, on every source, including the ones OpenAlex created itself: Poultry science journal ([`S4306522894`](https://api.openalex.org/sources/S4306522894?select=id,display_name,ids)) shows `4306522894`, which is not a [Microsoft Academic Graph (MAG)](https://en.wikipedia.org/wiki/Microsoft_Academic) id. So `filter=ids.mag:!null` matches every source, and the field alone doesn't tell you a venue came from MAG. The number does: below 4,200,000,000 it is MAG's own id for the venue, as on Nature ([`S137773608`](https://api.openalex.org/sources/S137773608?select=id,display_name,ids)), about 42,000 sources; from 4,200,000,000 up it was minted by OpenAlex. About 4,200 of the OpenAlex-minted sources took in a MAG venue when the two were merged, and their `mag` shows their own number, not that venue's MAG id. On works, by contrast, `mag` appears only on works that came from MAG.

### `display_name`
*String.* The name of the source (a journal or repository title). Every entity carries a `display_name`. Filterable and searchable via the [`search` parameter](/api/searching/).

### `issn_l`
*String.* The **linking ISSN** — the canonical [ISSN](https://en.wikipedia.org/wiki/International_Standard_Serial_Number) that groups a source's print and electronic ISSNs into one. This is OpenAlex's primary way of merging ISSN variants into a single source. Filterable, sortable, and groupable.

### `issn`
*List.* All [ISSNs](https://en.wikipedia.org/wiki/International_Standard_Serial_Number) known for this source (print and electronic), including the [`issn_l`](#issn_l). Null for sources without an ISSN (many repositories). Filterable, sortable, groupable; use `has_issn` to filter on presence.

### `host_organization`
*String.* The OpenAlex ID of the [publisher](/data/publishers/) (or, for a repository, the [institution](/data/institutions/)) that hosts this source. A repository with no institution on file, such as medRxiv, shows its publisher. Filter/sort/group_by; also available as `host_organization.id`. Filter by the publisher's country with `host_organization.country_code` (looked up at query time; parent publishers count).

### `host_organization_name`
*String.* The display name of the [`host_organization`](#host_organization), denormalized onto the source for convenience.

### `host_organization_lineage`
*List.* OpenAlex IDs tracing the [`host_organization`](#host_organization) up its [publisher](/data/publishers/) hierarchy (e.g. an imprint's parent, and its parent's parent). Filter/sort/group_by on the whole lineage to catch every source under a top-level publisher.

### `type`
*String.* The source's type — one of `journal`, `ebook platform`, `conference`, `repository`, `book series`, `other`, or `metadata`. Every source has exactly one; see [Source types](/data/source-types/) for the vocabulary and [About](/data/sources/#source-types) for counts. Filter/sort/group_by.

### `is_oa`
*Boolean.* True if OpenAlex treats the source as a fully [open-access](/data/works/open-access/) venue: it is on DOAJ's journal list, in SciELO, free on J-STAGE for its whole publishing span, or flagged [`is_high_oa_rate`](#is_high_oa_rate). Drives the gold-vs-hybrid/bronze status of the works inside it (see [About](/data/sources/#fully-oa-journals-and-open-access)). About 78,000 sources are `is_oa=true`. Filter/sort/group_by.

### `is_in_doaj`
*Boolean.* True if the source is on the journal list of the [Directory of Open Access Journals](https://doaj.org/) (DOAJ), which vets the legitimacy of fully-OA journals (about 23,700 sources). Being on DOAJ's journal list implies `is_oa=true`. Filter/sort/group_by; `is_in_doaj_since_year` records when the journal joined. DOAJ has a journal list and an article index, and OpenAlex has an attribute for each: [`is_in_doaj`](/data/sources/attributes/#is_in_doaj) on the journal and [`indexed_in:doaj`](/data/works/attributes/#indexed_in) on the work. A work in a DOAJ journal lacks `indexed_in:doaj` when DOAJ's article index holds no record of that article; see [DOAJ: journal list and article index](/data/source-lists/#doaj-journal-list-and-article-index).

### `is_in_doaj_since_year`
*Integer.* The year the source entered [DOAJ](https://doaj.org/)'s journal list; null if it isn't on it. Filter/sort.

### `is_core`
*Boolean.* True if the source is on the [CWTS Core sources list](https://doi.org/10.5281/zenodo.23890190) — the venues behind the [Leiden Ranking](https://open.leidenranking.com/) (about 40,000 sources in the 2026 edition). Not the same as the Web of Science Core Collection; see [About](/data/sources/#cwts-core-vs-web-of-science). Filter/sort/group_by.

### `listed_in`
*List of strings.* The external source lists this source appears on, by list id, e.g. `doaj`, `cwts-core` or `jufo-3`. Membership only — it says nothing about quality, and OpenAlex does not endorse any list (see [Allow lists](/data/sources/#allow-lists)). We keep adding lists, so this page doesn't name them all: see every list OpenAlex carries, with its maintainer, scope and loaded edition, at [openalex.org/source-lists](https://openalex.org/source-lists) or [`api.openalex.org/source-lists`](https://api.openalex.org/source-lists). `cwts-core` and `doaj` match [`is_core`](#is_core) and [`is_in_doaj`](#is_in_doaj).

Empty when the source is on no list. Filter/group_by; also available on works as `primary_location.source.listed_in`, `locations.source.listed_in` and `best_oa_location.source.listed_in`. New lists are added over time; the booleans above are kept for compatibility. Each id is a [source list](/data/source-lists/) entity carrying the maintainer, URL and loaded edition.

### `is_high_oa_rate`
*Boolean.* True if the source is on one of OpenAlex's lists of fully-OA journals outside DOAJ: journals of publishers that publish only OA (MDPI, Academic Journals, Edorium Journals), SciELO journals, journals that run Open Journal Systems, and a fixed list of high-OA journals carried over from an older pipeline. It is not measured from the source's works. Every `is_high_oa_rate` source is also [`is_oa`](#is_oa) (about 68,000 sources). See [About](/data/sources/#fully-oa-journals-and-open-access). Filter/sort/group_by; `is_high_oa_rate_since_year` records when this became true.

### `is_high_oa_rate_since_year`
*Integer.* The year the source became [`is_high_oa_rate`](#is_high_oa_rate); null otherwise. Filter/sort.

### `is_in_scielo`
*Boolean.* True if the source is part of the [SciELO](https://scielo.org/) network of open-access journals (predominantly Latin American). Present on the object; not currently exposed as a filter.

### `is_ojs`
*Boolean.* True if the source runs on [Open Journal Systems](https://pkp.sfu.ca/software/ojs/), the widely used open-source journal-publishing platform: one of its ISSNs appears in PKP's [Beacon](https://doi.org/10.7910/DVN/OCZNVY), the registry of journals PKP has seen running OJS, including installs with no recent publications (2026-07-18 edition). A platform flag; it says nothing about quality. Filter/sort/group_by.

### `is_preprint_repository`
*Boolean.* True if the source is a preprint repository (e.g. [arXiv](https://arxiv.org/), bioRxiv). Filter/sort/group_by.

### `is_suspected_hijacked`
*Boolean.* True if the source is the copy of a stolen journal title: someone publishes under a real journal's name (often with its ISSN), on lookalike websites or their own DOI prefix, without the journal's owners. OpenAlex gives the copy its own source, named "<Journal> (suspected hijacked)", and moves the copy's works to it, so the real journal keeps only its own works. The copy carries no ISSN, publisher or homepage: those belong to the real journal.

This is a claim about identity, not quality: the copy is not the same journal. A journal that was sold stays one source, even when the buyer runs it badly (see [No quality bar, by design](/data/sources/#no-quality-bar-by-design)). `false` means not flagged, never "checked and cleared". The filter is the list: [`sources?filter=is_suspected_hijacked:true`](https://api.openalex.org/sources?filter=is_suspected_hijacked:true).

Filter/sort/group_by; also on works as `primary_location.source.is_suspected_hijacked` and `locations.source.is_suspected_hijacked`, where `false` likewise means not flagged (a location with no source is never flagged). In the [snapshot](/access/snapshot/), a work's copy of the source object carries the field only when it is true.

### `oa_flip_year`
*Integer.* If the journal flipped from toll-access to open access, the year before its first OA year (its start year on the high-OA list, else the year it joined DOAJ); null when it was OA from its first issue or isn't fully OA. About 21,000 sources have one. Works published before the flip are hybrid/bronze, after it gold — see [About](/data/sources/#fully-oa-journals-and-open-access). Filter/sort.

### `apc_prices`
*List.* The source's list-price [APC](https://en.wikipedia.org/wiki/Article_processing_charge) as advertised, one entry per currency (`price`, `currency`). The listed price, not what any author paid. Filter/sort/group_by on `apc_prices.currency` and `apc_prices.price`. See [About](/data/sources/#apc-data).

### `apc_usd`
*Integer.* The [`apc_prices`](#apc_prices) list price converted to USD — a single comparable number across sources. Filter/sort/group_by.

### `apc_usd_by_year`
*List.* The source's USD list price by year (`year`, `price`), for each year with a price on record: about 12,400 journals, 2019–2025, from the [ScholCommLab APC dataset](https://doi.org/10.7910/DVN/AZ985C) (see [About](/data/sources/#apc-data)). Only observed years appear; gaps are not filled. Null for other sources. Present on the object and selectable, but not a filter: to get a publisher's price histories, filter on the publisher, select the field, and keep the rows where it isn't null, e.g. [`/sources?filter=host_organization_lineage:P4310319965,apc_usd:!null&select=id,display_name,issn_l,apc_usd_by_year`](https://api.openalex.org/sources?filter=host_organization_lineage:P4310319965,apc_usd:!null&select=id,display_name,issn_l,apc_usd_by_year) for Springer Nature and its imprints. A work's [`apc_list`](/data/works/attributes/#apc_list) takes its publication year's price from this list when there is one.

### `oa_works_count`
*Integer.* How many of the source's [`works_count`](/data/common-attributes/#works_count) works are [open access](/data/works/open-access/). Also appears per-year inside [`counts_by_year`](#counts_by_year).

### `first_publication_year`
*Integer.* The earliest publication year of any work in this source. Filter/sort.

### `last_publication_year`
*Integer.* The most recent publication year of any work in this source (ongoing journals show the current year). Filter/sort.

### `country_code`
*String.* The [ISO 3166-1 alpha-2](https://en.wikipedia.org/wiki/ISO_3166-1_alpha-2) country code of the source's home country (typically its publisher's). Filter/sort/group_by; `continent` and `is_global_south` are derived from it.

### `homepage_url`
*String.* The source's homepage on the web. Present on the object; not a filter.

### `societies`
*List.* Learned or scholarly societies associated with the source (each with an organization name and URL), e.g. a journal published on behalf of a society. Often empty.

### `alternate_titles`
*List.* Other names the source is known by (alternate or former titles), and for a journal with an NLM ID each of its NLM title abbreviations that isn't already its name or one of these, e.g. `J Biol Chem` for the Journal of Biological Chemistry and `J Am Med Assoc` for JAMA's former title. Searched by `search=`. Available as a column.

### `abbreviated_title`
*String.* The journal's title abbreviation as [NLM's catalog](https://www.ncbi.nlm.nih.gov/nlmcatalog/) gives it, the form PubMed and medical references cite: `J Biol Chem` for the [Journal of Biological Chemistry](https://api.openalex.org/sources/S140251998), `N Engl J Med` for the New England Journal of Medicine. Filled for the journals that carry an NLM ID (`ids.nlm`, about 35,000); the key is absent on other sources. A journal that changed its title takes the abbreviation that is its name (`JAMA`), else its current title's; its other NLM abbreviations are in `alternate_titles`. Searched by `search=`: `/sources?search=J Biol Chem` finds the journal.

### `topics`
*List.* The [topics](/data/topics/) most associated with the works published in this source, ranked, each with a `count` and its subfield/field/domain. See [Aboutness](/data/aboutness/). Filter on `topics.id`, or by the hierarchy with `topics.subfield.id`, `topics.field.id`, and `topics.domain.id` (OQL `subfield`, `field`, `domain`), e.g. [`/sources?filter=topics.subfield.id:1204`](https://api.openalex.org/sources?filter=topics.subfield.id:1204) for archaeology journals.

### `topic_share`
*List.* Like [`topics`](#topics), but scored by the source's *share* of each topic relative to all sources — surfacing the topics this source is disproportionately central to, not just its most frequent. Filter/sort/group_by on `topic_share.id`.

### `counts_by_year`
*List.* Per-year rollup: the source's `works_count` and `oa_works_count` published that year, and the `cited_by_count` its works received that year. See [Common attributes](/data/common-attributes/#counts_by_year), including why its sort direction isn't consistent across entity types.

### `summary_stats`
*Object.* Precomputed bibliometric indicators for the source: `2yr_mean_citedness` (a [journal impact factor](https://en.wikipedia.org/wiki/Impact_factor)-style measure: the citations received in the last full calendar year by the source's works published in the two years before it, divided by the number of those works, e.g. in 2026 the 2025 citations to its 2023 and 2024 works; every work counts except peer reviews), `h_index`, and `i10_index` (both over every work). Filter/sort/group_by on each. See [Common attributes](/data/common-attributes/#summary_stats).

### `works_count`
*Integer.* The number of [works](/data/works/) published in this source. See [Common attributes](/data/common-attributes/#works_count). Filter/sort/group_by.

### `cited_by_count`
*Integer.* Total [citations](/data/works/attributes/#cited_by_count) received across all of the source's works. See [Common attributes](/data/common-attributes/#cited_by_count). Filter/sort/group_by.

### `works_api_url`
*String.* A ready-made [Works API](/data/works/) URL that returns every work in this source — i.e. `api.openalex.org/works?filter=primary_location.source.id:S…`. A convenience link, not a filterable field.

### `created_date`
*String.* The date OpenAlex added the earliest of the source's works, not the date the source record was made (`YYYY-MM-DDTHH:MM:SS`; only the day is recorded, so the time is always `00:00:00`). Null on sources with no works, about 5.5% of sources. See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* The [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) UTC timestamp of the last change to the source object. See [Common attributes](/data/common-attributes/#updated_date).
