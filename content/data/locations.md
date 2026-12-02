---
title: "Locations"
updated: 2026-12-02
description: "Each place a version of a work is available — the publisher's site, a repository, a preprint server — with its version, license, and open-access status; what every attribute means, and how to list, filter, search and group locations directly at /locations."
tags: ["reference"]
entity:
  linksTo:
    - "works"
    - "sources"
---
A **location** is a place where a version of a [work](/data/works/) is available: the publisher's website, an institutional or subject repository, a preprint server. One work can have many locations — the same paper hosted as the version of record at the publisher, as an accepted manuscript in a repository, and as a submitted preprint on arXiv. Locations are a [component](/data/component/) entity: OpenAlex doesn't mint an ID for them, and you'll most often meet them inline on a work, in the [`locations`](/data/works/attributes/#locations) list plus the [`primary_location`](/data/works/attributes/#primary_location) and [`best_oa_location`](/data/works/attributes/#best_oa_location) pointers. But they are also a queryable entity in their own right: the [`/locations`](https://api.openalex.org/locations) endpoint lists, filters, searches, and groups every harvested copy directly, and each copy is addressable by a namespaced id like `doi:10.7717/peerj.4375` or `pmh:oai:arXiv.org:cond-mat/0404022` (see [In the API](#in-the-api)). You can browse them the same way in the web app at [openalex.org/locations](https://openalex.org/locations).

Locations are where OpenAlex starts. Every copy we harvest arrives as a location, and the core job of building the catalog is [matching locations into works](/data/works/#how-locations-become-works): recognizing that the arXiv preprint, the journal article, and the repository manuscript are three locations of one work.

## About

### One location per version

A work exists in several forms — the author's **submitted** manuscript, the peer-reviewed **accepted** manuscript, and the publisher's **published** version of record — often hosted in different places. Each location carries a [`version`](#version) field recording which of these it holds, following the [DRIVER Guidelines](https://wiki.surfnet.nl/display/DRIVERguidelines/DRIVER-VERSION+Mappings) standard: `publishedVersion` (most authoritative), `acceptedVersion`, then `submittedVersion`.

### Where locations come from

The publisher location comes from the work's own source record (the DOI's landing page and metadata). The repository and preprint locations come from **harvesting** open copies across the web — the same Unpaywall-style approach that scans institutional repositories, subject repositories (arXiv, PubMed Central, HAL, Zenodo), and aggregators (DOAJ, Europe PMC) for freely available versions of the work. Each distinct copy OpenAlex finds becomes a location, with its own hosting [`source`](#source), [`license`](#license), and open-access status. Locations always point at someone else's copy; OpenAlex's own cached full text for a work lives separately, in the work's [`content_urls`](/data/works/attributes/#content_urls) (see [Fulltext](/access/fulltext/)).

### Works with many locations

Most works have a handful of locations, but a few have hundreds, and one has more than a thousand. To keep lists fast, a work in a list of works (`/works?filter=…`, `/works?search=…`) shows only its first 100 locations. Nothing is lost:

- The single-work endpoint ([`/works/W4392145873`](https://api.openalex.org/works/W4392145873)) and the [snapshot](/access/snapshot/) carry every location.
- [`locations_count`](/data/works/attributes/#locations_count) is always the full number, so `locations_count:>100` finds the works whose list entry is shortened.
- Every location filter and group_by (`locations.source.id`, `repository`, `doi`, `locations.landing_page_url`, `locations.version`, …) searches all of a work's locations, so a work can match on a location its list entry doesn't show. Fetch the work by itself to see it.
- The [`/locations`](#the-locations-endpoint) endpoint lists every copy as its own row.

### Best-OA selection

From all of a work's locations, OpenAlex designates a [`primary_location`](/data/works/attributes/#primary_location) (the copy closest to the version of record — for a journal article, the published full text at the publisher) and a [`best_oa_location`](/data/works/attributes/#best_oa_location) (the best *freely readable* copy, or null if none). "Best OA" is scored: the location must be OA; publisher beats repository; `publishedVersion` beats `acceptedVersion` beats `submittedVersion`; a direct PDF link beats none; and major repositories (PubMed Central, arXiv) rank above others. This is what feeds the work's [`open_access`](/data/works/attributes/#open_access) `oa_url` and `oa_status`.

### The location to cite

From [FIELD SHIP DATE], every work has `citation_location`: the location to cite. `primary_location` is the best place to find the work. Both are in the work's [`locations`](/data/works/attributes/#locations) and have the same shape, filters and group_by keys. On most works they are the same location.

They differ when only a PubMed record names the work's journal: you find the work at PubMed or a repository, but you cite the journal. From [LISTING SHIP DATE], such a work has one more location, for the journal. We add it only when the PubMed record's ISSNs name exactly one journal we have, and we hold no record of the work at a journal, conference or book series and no Crossref or DataCite record of it.

That location's [`source`](#source) is the journal. It has no link, its [`version`](#version) is `publishedVersion`, [`is_oa`](#is_oa) is false, and it is never `primary_location` or `best_oa_location`. If we later find a copy at the journal, that copy replaces it. Its provider is the journal, not PubMed.

For example, on [W2410216766](https://api.openalex.org/works/W2410216766) (1975), `primary_location` is [its PubMed page](https://pubmed.ncbi.nlm.nih.gov/2056) and `citation_location` is the journal:

```json
"citation_location": {
  "id": "listing:pmid:2056",
  "is_oa": false,
  "landing_page_url": null,
  "pdf_url": null,
  "source": {
    "id": "https://openalex.org/S2756166804",
    "display_name": "Annales de l'anesthésiologie française",
    ...
  },
  "version": "publishedVersion",
  ...
}
```

## Attributes

This is the dictionary of every attribute on a **location** object as it appears inline on a work, in [`locations`](/data/works/attributes/#locations), [`primary_location`](/data/works/attributes/#primary_location), [`best_oa_location`](/data/works/attributes/#best_oa_location), and [`citation_location`](#the-location-to-cite). Locations are a component entity, so they carry none of the [common attributes](/data/common-attributes/): no minted OpenAlex ID, no `display_name`, no `works_count`. The [`id`](#id) is a *namespaced* handle built from the identifier the copy was harvested under, not an `L…`-style OpenAlex ID. Rows from the [`/locations`](#the-locations-endpoint) endpoint carry a superset of these attributes; the extras are listed [below](#extra-attributes-on-locations-rows).

### `id`
*String.* The location's namespaced id: the identifier this copy was harvested under, prefixed with its namespace — `doi:10.7717/peerj.4375`, `pmh:oai:arXiv.org:cond-mat/0404022` (an OAI-PMH record id, for repository copies), `pmid:29456894`, `mag:1000037129`. From [LISTING SHIP DATE], the id of a [journal location that comes from a PubMed record](#the-location-to-cite) is `listing:` and that record's id, e.g. `listing:pmid:2056`. Ids contain `/` and `:` and are **case-sensitive**, so copy them verbatim. Fetch the full record at `/locations/{id}` (see [Fetching one location](#fetching-one-location)). The id is stable for the underlying harvested record: when duplicate works are merged, the surviving work carries the location and its `id` with it, which is how snapshot consumers [trace merges](/access/sync/#tracing-merges-location-ids-move-to-the-surviving-work).

### `doi`
*String.* The DOI of this copy, as a lowercase URL, e.g. `https://doi.org/10.7717/peerj.4375`, or null. A Crossref or DataCite copy carries the DOI it was registered under. A repository, PubMed, or MAG copy carries the work's DOI when its own record names that DOI and no Crossref or DataCite copy of the work holds it; otherwise it is null. A work with more than one DOI (say, a preprint DOI and a journal DOI) shows each on its own location, while the work's own [`doi`](/data/works/attributes/#doi) holds one of them. The works [`doi` filter](/data/works/attributes/#doi) matches any of them. See [DOIs](/data/works/dois/).

### `is_oa`
*Boolean.* True if this specific copy is a free-to-read full text (OpenAlex's broad definition: readable without paying or logging in). A work can have some OA locations and some not.

### `landing_page_url`
*String.* The URL of the page describing and linking to this copy of the work — for a publisher location, the DOI URL; for a repository, the record page. From [LISTING SHIP DATE], a location may have no link: `landing_page_url` and [`pdf_url`](#pdf_url) are then both null. Every location has a link or a [`source`](#source).

### `pdf_url`
*String.* A direct link to a full-text PDF of this copy, or null when only a landing page is known, or the location has no link. A direct PDF link is one of the tie-breakers in best-OA scoring. This is the host's PDF, not OpenAlex's cached copy; for that, see [`content_urls`](/data/works/attributes/#content_urls).

### `source`
*Object.* The dehydrated [source](/data/sources/) hosting this copy — the journal, repository, or platform. Keys include `id`, `display_name`, `issn_l`, `issn`, `is_oa`, `is_in_doaj`, `is_core`, [`listed_in`](/data/sources/attributes/#listed_in), `type`, and the host organization (`host_organization`, `host_organization_name`, `host_organization_lineage`, `host_organization_lineage_names`). May be null for locations whose host isn't a known source. `is_in_doaj` here is the journal-level DOAJ attribute (the journal is on DOAJ's journal list); whether DOAJ's article index holds a record of the work itself is `indexed_in:doaj` on the work (see [DOAJ: journal list and article index](/data/source-lists/#doaj-journal-list-and-article-index)).

### `license`
*String.* The license this copy is available under, as a normalized short code, e.g. `cc-by`, `cc-by-sa`, or null if unknown. Different locations of the same work can carry different licenses. On a work, a copy that isn't open ([`is_oa`](#is_oa) false) has no license unless a [curation](/data/curations/) set one: a licence notice on a closed copy's page, such as a figure credit or a government-work notice, doesn't make the copy available under it. Rows from the [`/locations`](#the-locations-endpoint) endpoint are the harvested records and keep the license as harvested.

### `license_id`
*String.* The OpenAlex ID for the [license](/data/licenses/), e.g. `https://openalex.org/licenses/cc-by` — the canonical handle for the same license named in [`license`](#license).

### `version`
*String.* Which version this copy holds: `publishedVersion`, `acceptedVersion`, or `submittedVersion` (or null when it can't be determined). See [One location per version](#one-location-per-version) for what each value means.

### `is_accepted`
*Boolean.* True if this copy is at least an accepted manuscript — i.e. `version` is `acceptedVersion` or `publishedVersion`. A convenience flag so you don't have to compare version strings.

### `is_published`
*Boolean.* True if this copy is the published version of record — i.e. `version` is `publishedVersion`.

### `raw_source_name`
*String.* The hosting venue's name exactly as it arrived on the record, before it was matched to a [source](/data/sources/) — the unnormalized input behind [`source`](#source).

### `raw_type`
*String.* The work's type as this location's source labeled it (e.g. `journal-article`), before normalization to the work's OpenAlex [`type`](/data/works/attributes/#type).

### Extra attributes on `/locations` rows

A row from the [list endpoint](#the-locations-endpoint) is the harvested record itself. It has the attributes above, except that the hosting source is flattened to `source_id` and `source_name` (no nested `source` object) and the inline conveniences `is_accepted`, `is_published`, `license_id`, and `raw_source_name` are absent. Rows carry [`doi`](#doi) too. On top of those it carries:

| Attribute | Type | Meaning |
|---|---|---|
| `work_id` | String | The OpenAlex ID of the [work](/data/works/) this copy was matched into. |
| `native_id` | String | The bare identifier the copy was harvested under (`10.7717/peerj.4375`, `oai:arXiv.org:cond-mat/0404022`): the `id` without its namespace prefix. |
| `native_id_namespace` | String | Which identifier system `native_id` belongs to: `doi`, `pmh`, `pmid`, `mag`, or `openalex_curation`. |
| `provenance` | String | Which pipeline delivered the record: `crossref`, `datacite`, `pubmed`, `mag`, `repo` (OAI-PMH harvest), `repo_backfill`, or `curation`. |
| `endpoint_id` | String | For repository copies, the id of the OAI-PMH endpoint the record was harvested from; null for publisher records. Filter on it to see everything harvested from one repository. |
| `title` | String | The title as it appears on this copy's record. This is what `search=` matches. |
| `type` | String | The normalized [work type](/data/work-types/) declared on this copy's record; `raw_type` keeps the source's own label. |
| `source_id`, `source_name`, `publisher` | String | The hosting [source](/data/sources/) as an OpenAlex ID, the source name as it arrived on the record, and the publisher named on the record. |
| `language` | String | The record's language code. |
| `is_retracted` | Boolean | Whether this copy's record is flagged as retracted. |
| `ids`, `urls` | List | Every identifier on the record (each with its `namespace`) and every URL (each with a `content_type`). |
| `merge_key` | Object | The keys used to [match this location into a work](/data/works/#how-locations-become-works): `doi`, `arxiv`, `pmid`, `title_author`. |
| `ingested_at` | Datetime | When OpenAlex fetched this copy; for repository copies, the harvest time. It is accurate for recently added copies and spottier for older ones, many of which have no value. Expect one big spike on `2025-01-16`, the day we [moved everything over to Walden](https://blog.openalex.org/openalex-rewrite-walden-launch/). Never a publication date. Filterable with ranges (`ingested_at:>2026-09-01`) and sortable. |

## In the API

Locations reach you two ways: inline on works, and directly from their own endpoint.

### Inline on works

Select [`locations`](/data/works/attributes/#locations), [`primary_location`](/data/works/attributes/#primary_location), or [`best_oa_location`](/data/works/attributes/#best_oa_location) on a [work](/data/works/) and the location objects appear inline. Works can be filtered on location attributes with dotted filter keys, available on all three location slots — for example:

- `locations.is_oa`, `locations.version`, `locations.license`, `locations.license_id`
- `locations.source.id`, `locations.source.type`, `locations.source.is_in_doaj`, `locations.source.is_core`, `locations.source.listed_in` (values are [source list](/data/source-lists/) ids)
- the same keys under `primary_location.` and `best_oa_location.` (e.g. `best_oa_location.is_oa`, `primary_location.source.id`)
- from [FIELD SHIP DATE], every `primary_location.` key also works under `citation_location.` (e.g. `citation_location.source.id`)

See [Filtering](/api/filtering/) for the syntax and the [Works reference](/data/works/) for the complete list of location filter keys.

### The `/locations` endpoint

[`api.openalex.org/locations`](https://api.openalex.org/locations) lists every harvested copy as its own row (about 650 million of them), with the standard [filter](/api/filtering/), [search](/api/searching/), [sort](/api/sorting/), [group_by](/api/grouping/), [select](/api/selecting-fields/), and [paging](/api/paging/) mechanics. Use it when the question is about copies rather than works: what one repository has contributed, which versions and licenses are out there, what arrived last week.

```bash
# Accepted manuscripts that are free to read
https://api.openalex.org/locations?filter=version:acceptedVersion,is_oa:true

# Everything harvested from arXiv (S4306400194), excluding preprints
https://api.openalex.org/locations?filter=source_id:S4306400194,version:!submittedVersion

# Every copy of one work
https://api.openalex.org/locations?filter=work_id:W1000037129

# Everything harvested from one OAI-PMH endpoint
https://api.openalex.org/locations?filter=endpoint_id:b2cf508dd15910823cc

# Every copy carrying a DOI (short or URL form, any case; OR up to 100 with |)
https://api.openalex.org/locations?filter=doi:10.7717/peerj.4375

# Look a record up by the identifier it was harvested under
https://api.openalex.org/locations?filter=native_id:oai:digital.csic.es:10261/28939

# Records ingested since September 1, newest first
https://api.openalex.org/locations?filter=ingested_at:>2026-09-01&sort=ingested_at:desc

# Title search (same as filter=title.search:climate)
https://api.openalex.org/locations?search=climate
```

Filterable and groupable: `is_oa`, `version`, `license`, `language`, `type`, `raw_type`, `provenance`, `native_id`, `native_id_namespace`, `source_id`, `source_name`, `publisher`, `endpoint_id`, `work_id`, `is_retracted`, `title`, and `id`. `doi` is filterable and sortable but not groupable; it matches short (`10.7717/peerj.4375`) and URL forms case-insensitively. `ingested_at` is filterable (with ranges) and sortable but not groupable. `search=` matches the copy's title. The live list, with operators, is at [`/properties/locations`](https://api.openalex.org/properties/locations).

Group counts answer the corpus-wide questions:

```bash
# How many copies of each version exist?
https://api.openalex.org/locations?group_by=version

# The license mix across every copy
https://api.openalex.org/locations?group_by=license

# Which versions arXiv holds
https://api.openalex.org/locations?filter=source_id:S4306400194&group_by=version
```

### Fetching one location

`GET /locations/{id}` returns the full row. The bare namespaced id, the `locations/`-prefixed key, and the full openalex.org URL pasted as-is are all accepted:

```bash
https://api.openalex.org/locations/doi:10.7717/peerj.4375
https://api.openalex.org/locations/locations/doi:10.7717/peerj.4375
https://api.openalex.org/locations/https://openalex.org/locations/doi:10.7717/peerj.4375
https://api.openalex.org/locations/pmh:oai:digital.csic.es:10261/28939
```

Unlike OpenAlex IDs, location ids are **case-sensitive** and contain `/` and `:`. Copy them verbatim from a response; `doi:10.7717/PEERJ.4375` is a 404.

### In OQL

[OQL](/access/oql/) treats locations like any other entity. Run these at the API root (`GET /?oql=…`), or paste them into the web app at [openalex.org/locations](https://openalex.org/locations):

```
get locations where version is publishedVersion
get locations where license is [CC-BY](cc-by)
get locations where title has climate
get locations where source is [arXiv (Cornell University)](S4306400194); then, group those locations by version
get locations; then, group those locations by license
```
