---
title: "Languages"
updated: 2026-12-12
description: "The languages a work's metadata can be in, the ISO 639-1 standard behind the list, the fields on a language object, and how to filter works by language."
tags: ["reference"]
source_id: "api-reference/languages"
source_url: "https://developers.openalex.org/api-reference/languages"
source_updated: "2026-02-17"
entity:
  example: "languages/en"
  api: "languages"
  linksTo:
    - "works"
---
A **language** is the language a [work](/data/works/) is written in, identified by a two-letter [ISO 639-1](https://en.wikipedia.org/wiki/List_of_ISO_639-1_codes) code: `en` for English, `es` for Spanish, `zh` for Chinese. An article in Russian with an English title and abstract is Russian. Languages are a [vocabulary](/data/vocabulary/): a fixed, standardized list OpenAlex attaches handles to rather than inventing. Each work carries a single [`language`](/data/works/attributes/#language).

We don't hold every article's text, so we work it out from what we have. The start is the title and the beginning of the abstract, read with the fastText language identifier (lid.176), else the language the source record declares. Where we hold the article's text and it is clearly in another language, the text decides, in the cases listed under [`language`](/data/works/attributes/#language). Everywhere else the value follows the title and abstract (for some book chapters and repository records with short titles, the language of the book or the one the source declares), so an article we hold no text for can still read `en` because its title and abstract are in English. It is unset when nothing gives a language. A record with no abstract that is a specimen (a DataCite "Digital Specimen" or "Specimen") or whose title is only a web address gets no detected language: a species name or a URL has no language to read. A language's OpenAlex ID looks like `https://openalex.org/languages/en`; fetch one at [`api.openalex.org/languages/en`](https://api.openalex.org/languages/en).

## About

We don't build the list — we adopt [ISO 639-1](https://en.wikipedia.org/wiki/List_of_ISO_639-1_codes), the standard two-letter language codes, and add live counts of the works detected in each. Detection is per-work and automatic (see the work [`language`](/data/works/attributes/#language) field). There are 182 languages.

A work's `language` can also be a three-letter [ISO 639-3](https://en.wikipedia.org/wiki/ISO_639-3) code, for a language that has no ISO 639-1 code: `ceb` (Cebuano, about 42,000 works) and `war` (Waray, about 12,000) are the largest. These codes work in `filter=language:ceb` and `group_by=language` (with no display name), but have no language record: [`/languages/ceb`](https://api.openalex.org/languages/ceb) returns 404.

## Values

The full list of 182 languages is at [`api.openalex.org/languages`](https://api.openalex.org/languages) — page through with `per_page=200` to pull every one. A sample of the largest by works count:

| Code | Language |
|------|----------|
| `en` | English |
| `de` | German |
| `es` | Spanish |
| `fr` | French |
| `ja` | Japanese |
| `pt` | Portuguese |
| `zh` | Chinese |
| `ru` | Russian |
| `it` | Italian |
| `id` | Indonesian |
| `ko` | Korean |
| `nl` | Dutch |

## Attributes

The top-level fields on a **language** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`display_name`](/data/common-attributes/#display_name), [`works_count`](/data/common-attributes/#works_count), [`cited_by_count`](/data/common-attributes/#cited_by_count), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/).

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this language, e.g. `https://openalex.org/languages/en`. The final path segment is the ISO 639-1 code. See [Common attributes](/data/common-attributes/#id).

### `display_name`
*String.* The language's English name, e.g. `English`. See [Common attributes](/data/common-attributes/#display_name).

### `works_count`
*Integer.* How many works OpenAlex has detected in this language, counted [the way every `works_count` is](/data/common-attributes/#works_count): every corpus, minus pieces of other works. So [`works_api_url`](#works_api_url), which lists only the default view, usually gives fewer works, and adding `corpus=all` to it can give more.

### `cited_by_count`
*Integer.* Total citations across those works. See [Common attributes](/data/common-attributes/#cited_by_count).

### `works_api_url`
*String.* A ready-made [Works](/data/works/) API URL for every work in this language (`filter=language:<CODE>`).

### `created_date`
*String.* When the language record was added to OpenAlex (`YYYY-MM-DDTHH:MM:SS`, an ISO 8601 date and time). See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* When the language record last changed. See [Common attributes](/data/common-attributes/#updated_date).

## In the API

The Languages endpoint is at [`api.openalex.org/languages`](https://api.openalex.org/languages). Fetch one by code — [`/languages/en`](https://api.openalex.org/languages/en) — or list them all.

Languages are most useful as a filter on [works](/data/works/): `filter=language:fr` returns works whose metadata is in French, and `group_by=language` breaks any result set down by language. See [Filtering](/api/filtering/) for the full syntax and the [endpoints index](/api/endpoints/) for every endpoint. See also the work [`language`](/data/works/attributes/#language) field for how the value is assigned.
