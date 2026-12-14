---
title: "Funders"
updated: 2026-12-14
description: "What a funder is, where the funder list and funding links come from, and what every attribute on a funder object means."
tags: ["reference"]
source_id: "api-reference/funders"
source_url: "https://developers.openalex.org/api-reference/funders"
source_updated: "2026-02-17"
entity:
  example: "F4320332161"
  api: "funders"
  linksTo:
    - "awards"
    - "works"
---
A **funder** is an organization that funds research — a government agency, foundation, or charity. OpenAlex tracks [about 40,000 funders](https://api.openalex.org/funders), and each connects to the [works](/data/works/) it funded and to the specific [awards](/data/awards/) (grants) that funded them. A funder's OpenAlex ID looks like `F4320332161`; fetch one at [`api.openalex.org/funders/F4320332161`](https://api.openalex.org/funders/F4320332161) (the US National Institutes of Health).

> [!claude]
> You can profile a funder in one ask: *"Profile the National Natural Science Foundation of China (F4320321001): top fields, open-access share, and the trend by year."* Set up once: [Using OpenAlex with an AI assistant](/how-to/ai-assistants/).

## About

### Where funders come from

Funders are [native entities](/data/native/): OpenAlex decides which real-world organizations count as distinct funders and mints an ID for each. The list began with the [Crossref Open Funder Registry](https://www.crossref.org/services/funder-registry/), where each funder has a Funder DOI (e.g. `10.13039/100000002` for the NIH). New funders now come from [ROR](https://ror.org/). Records are enriched with names, homepages, logos, and country from [Wikidata](https://www.wikidata.org/) and [ROR](https://ror.org/). Those registries are also where the external IDs in [`ids`](#ids) come from: the Crossref funder ID and DOI, plus ROR and Wikidata IDs where they exist. The Crossref IDs are there for looking a funder up; we no longer use them to match funders to works.

### How funders connect to works

OpenAlex doesn't observe funding directly; it reads it off the works. Funding mentions come from two places: metadata (from Crossref, Europe PMC, DataCite, PubMed or a funder's own grant records), and the paper itself, where we read the acknowledgments and funding statements in PDFs and on landing pages. More than half of all funder links come only from the paper's text. When either names a funder or a grant, OpenAlex matches that mention to a funder in this list and to the specific [award](/data/awards/) if one is identified. Roll-up counts live on the funder: [`works_count`](#works_count) is how many works name this funder, [`awards_count`](#awards_count) is how many distinct grants OpenAlex has recorded for it, and [`cited_by_count`](#cited_by_count) sums citations across those works. See [Awards](/data/awards/) for how individual grants are built.

### Lineage and hierarchy

Unlike [publishers](/data/publishers/) and [institutions](/data/institutions/), funders are **flat** in OpenAlex: a funder object carries no parent, no children, and no `lineage` field, so there's no funder tree to roll a sub-agency up into its parent department the way you can roll an imprint up to its publishing group. (The underlying [Crossref funder registry](https://www.crossref.org/services/funder-registry/) does record some parent/child relationships between funders, but OpenAlex does not currently surface them.) To connect a funder to the *same* organization in another role, use [`roles`](#roles) below.

### Roles

A single real-world organization can act as more than one kind of OpenAlex entity: a national agency is a **funder**, but the same organization is often also an **[institution](/data/institutions/)** (when its own staff do research) and sometimes a **[publisher](/data/publishers/)**. [`roles`](#roles) links those alter egos together, so you can hop from the funder record to the institution or publisher record for the same organization. Two records are linked when they carry the same [ROR](https://ror.org/) id, and the links are rebuilt every day, so a record with no ROR id has no roles beyond its own.

### Failure modes

Because funders are inferred and matched, they can be wrong: a work can be linked to the wrong funder when two have similar names, a funder mentioned only by a noisy free-text string may not match (so a work that *was* funded shows no funder), two records for one funder may not yet be merged, or a small funder may be absent from the source registries and so missing here. These are [curatable](/data/curations/).

## Attributes

This is the canonical dictionary of every attribute on a **funder** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`ids`](/data/common-attributes/#ids), [`display_name`](/data/common-attributes/#display_name), [`works_count`](/data/common-attributes/#works_count), [`cited_by_count`](/data/common-attributes/#cited_by_count), [`summary_stats`](/data/common-attributes/#summary_stats), [`counts_by_year`](/data/common-attributes/#counts_by_year), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/); funder-specific notes are below.

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this funder, e.g. `https://openalex.org/F4320332161`. See [Common attributes](/data/common-attributes/#id).

### `ids`
*Object.* All known external identifiers for this funder, as URIs or bare values. Funder keys: `openalex`, `ror`, `wikidata`, `crossref` (the [Crossref funder registry](https://www.crossref.org/services/funder-registry/) ID), and `doi` (the Funder DOI). See [Common attributes](/data/common-attributes/#ids).

### `display_name`
*String.* The funder's name, e.g. `National Institutes of Health`. See [Common attributes](/data/common-attributes/#display_name). Filterable and searchable; not available as a `group_by`.

### `alternate_titles`
*List.* Other names the funder is known by, including acronyms (`NIH`) and names in other languages.

### `description`
*String.* A short description of the funder, usually pulled from [Wikidata](https://www.wikidata.org/) (e.g. "US government medical research agency").

### `country_code`
*String.* The [ISO 3166-1 alpha-2](https://en.wikipedia.org/wiki/ISO_3166-1_alpha-2) code of the country the funder is based in. Unlike a [publisher's](/data/publishers/#country_codes) list, a funder has a single home country.

### `is_global_south`
*Boolean.* Whether the funder is based in the [Global South](https://en.wikipedia.org/wiki/Global_South). Not part of the funder object: it is a filter and group_by only (`filter=is_global_south:true`), worked out from [`country_code`](#country_code) when you query. Handy for equity analyses.

### `awards_count`
*Integer.* The number of distinct [awards](/data/awards/) (grants) OpenAlex has recorded for this funder.

### `awards_api_url`
*String.* A ready-made [Awards](/data/awards/) API URL for this funder's awards, e.g. `https://api.openalex.org/awards?filter=funder.id:F4320332161`.

### `homepage_url`
*String.* The URL of the funder's homepage.

### `image_url`
*String.* A URL to the funder's logo or a representative image (usually from [Wikimedia Commons](https://commons.wikimedia.org/)).

### `image_thumbnail_url`
*String.* Like [`image_url`](#image_url), but scaled down for a thumbnail (a `width` parameter is appended).

### `works_count`
*Integer.* The number of works that name this funder. See [Common attributes](/data/common-attributes/#works_count).

### `cited_by_count`
*Integer.* Total citations received across all works this funder funded. See [Common attributes](/data/common-attributes/#cited_by_count).

### `works_api_url`
*String.* A ready-made [Works](/data/works/) API URL for the works that name this funder, e.g. `https://api.openalex.org/works?filter=funders.id:F4320332161`. A convenience link, not a stored value; follow it to page through the works.

### `summary_stats`
*Object.* Precomputed bibliometric indicators (`2yr_mean_citedness`, `h_index`, `i10_index`) over the funder's works. See [Common attributes](/data/common-attributes/#summary_stats).

### `counts_by_year`
*List.* Works published and citations received per year (the works this funder funded); funder rollups also carry `oa_works_count` per year. See [Common attributes](/data/common-attributes/#counts_by_year).

### `roles`
*List.* The other OpenAlex entities that are the *same real-world organization* — each a `{ role, id, works_count }` object where `role` is one of `funder`, `institution`, or `publisher`. See [Roles](#roles). Filter on `roles.id`.

### `created_date`
*String.* The date this funder was added to OpenAlex (`YYYY-MM-DDTHH:MM:SS`, an ISO 8601 date and time). See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* The [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) UTC timestamp of the last change to this funder object. See [Common attributes](/data/common-attributes/#updated_date).

## In the API

The Funders endpoint is at [`api.openalex.org/funders`](https://api.openalex.org/funders). Fetch a single funder by ID — [`/funders/F4320332161`](https://api.openalex.org/funders/F4320332161) — or a list, and [filter](/api/filtering/), [search](/api/searching/), [sort](/api/sorting/), [group](/api/grouping/), and [page](/api/paging/) over the fields above. To find the works a funder funded, filter [works](/data/works/) on `funders.id`; for the individual grants, see [awards](/data/awards/). For the full list of endpoints see the [endpoints index](/api/endpoints/).
