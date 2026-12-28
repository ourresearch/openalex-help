---
title: "Continents"
updated: 2026-12-26
description: "The seven continents in OpenAlex, the fields on a continent object, and how to filter and group works, authors, and institutions by continent."
tags: ["reference"]
source_id: "api-reference/continents"
source_url: "https://developers.openalex.org/api-reference/continents"
source_updated: "2026-02-17"
entity:
  example: "continents/Q15"
  api: "continents"
  linksTo:
    - "countries"
    - "works"
---
A **continent** is one of the major geographic regions of the world — Africa, Asia, Europe, and so on. Continents are a [vocabulary](/data/vocabulary/): a fixed, crisply-existing list that OpenAlex simply attaches a handle to. Each [country](/data/countries/) belongs to exactly one continent, so a continent is really a convenient roll-up of countries — handy for filtering works by geographic region or comparing research output across parts of the world. Continents are used on the same entities as countries: [institutions](/data/institutions/), [authors](/data/authors/), and [works](/data/works/). A continent's OpenAlex ID looks like `https://openalex.org/continents/Q15`; fetch one at [`api.openalex.org/continents/Q15`](https://api.openalex.org/continents/Q15).

## About

Continents are the standard seven-continent model, with each [country](/data/countries/) assigned to one via its [ISO 3166](https://en.wikipedia.org/wiki/ISO_3166) code. OpenAlex keys each continent by its [Wikidata](https://www.wikidata.org/) QID (e.g. `Q15` for Africa) and adds live scholarly counts on top.

## Values

There are seven continents — the complete list:

| ID | Continent | Countries |
|----|-----------|:---------:|
| `Q15` | Africa | 57 |
| `Q18` | South America | 15 |
| `Q46` | Europe | 52 |
| `Q48` | Asia | 54 |
| `Q49` | North America | 41 |
| `Q51` | Antarctica | 3 |
| `Q55643` | Oceania | 25 |

## Attributes

The top-level fields on a **continent** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`ids`](/data/common-attributes/#ids), [`display_name`](/data/common-attributes/#display_name), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/).

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this continent, e.g. `https://openalex.org/continents/Q15`. The final path segment is the [Wikidata](https://www.wikidata.org/) QID. Country rows in the [snapshot](/access/snapshot/#how-the-snapshot-differs-from-the-api) also carry `continent_id`, an internal number from 1 to 7 (1 Africa, 2 Antarctica, 3 Asia, 4 Europe, 5 North America, 6 Oceania, 7 South America); it is not an OpenAlex ID, so use this `id`, which country records carry as [`continent.id`](/data/countries/#continent). See [Common attributes](/data/common-attributes/#id).

### `ids`
*Object.* External identifiers for the continent: `openalex` and `wikidata`.

### `display_name`
*String.* The continent's English name, e.g. `Africa`. See [Common attributes](/data/common-attributes/#display_name).

### `description`
*String.* A short one-line description (typically just "continent").

### `display_name_alternatives`
*List.* Other names for the continent, when any exist.

### `countries`
*List.* The [countries](/data/countries/) on this continent, each a dehydrated `{ id, display_name }`.

### `created_date`
*String.* When the continent record was added to OpenAlex (`YYYY-MM-DDTHH:MM:SS`, an ISO 8601 date and time). See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* When the continent record last changed. See [Common attributes](/data/common-attributes/#updated_date).

## In the API

The Continents endpoint is at [`api.openalex.org/continents`](https://api.openalex.org/continents). Fetch one by ID — [`/continents/Q15`](https://api.openalex.org/continents/Q15) — or list all seven.

To use continents as a filter on other entities, filter [works](/data/works/) by author continent with `filter=authorships.institutions.continent:africa` (the lowercased continent name, with an underscore for a space as in `south_america`, or the Wikidata ID, as in `Q18`), and group works by continent with `group_by=authorships.institutions.continent`. Despite `institutions` in its name, the works filter rolls up [`authorships.countries`](/data/authorships/#countries), so it also counts an author whose country we read from the affiliation's address when no institution matched. To see why a work matched, read each author's `countries`: its `institutions` can be empty. The Global South filter, `authorships.institutions.is_global_south`, works the same way. For matched institutions only, filter by country with `authorships.institutions.country_code`. See [Filtering](/api/filtering/) for the full syntax and the [endpoints index](/api/endpoints/) for every endpoint. Related: [countries](/data/countries/).
