---
title: "Attributes"
updated: 2027-01-01
description: "The canonical dictionary of every attribute on a work object — what each one means, where it comes from, and its quirks."
tags: ["reference"]
---
This is the canonical dictionary of every attribute on a **work** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`ids`](/data/common-attributes/#ids), [`display_name`](/data/common-attributes/#display_name), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/); works-specific notes on them are below.

The free public [snapshot](/access/snapshot/) is a quarterly release, so attributes added since its 14 October 2026 release (`is_pulled`, `pull_notice_works`, `parent_works`, `lineage`, `child_works_count`, `publication_date_precision`, `is_traditional`, `alternate_titles` and `reviewed_by_count`, and the `arxiv` and `isbn` keys of `ids`) reach it in the next release, on 13 January 2027; that release also drops `volume`. The [daily snapshot](/access/snapshot/#the-daily-snapshot-bucket-member-and-partner) has them now.

## Attributes

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this work, e.g. `https://openalex.org/W2741809807`. See [Common attributes](/data/common-attributes/#id).

### `ids`
*Object.* All known external identifiers for this work, as URIs where possible; keys for unknown IDs are omitted. Work-specific keys: `openalex`, `doi`, `mag` (Microsoft Academic Graph integer ID), `pmid` (PubMed), `pmcid` (PubMed Central), `arxiv` ([arXiv](https://arxiv.org/)). Books also have `isbn`: a list of the book's ISBNs (print and e-book alike), each a 13-digit ISBN-13 with no hyphens; an ISBN-10 is converted. Example: [`["9781402071935", "9781461511656"]`](https://api.openalex.org/works/W102352023). We take them from the book's records at Crossref and CiNii Books, from a repository's record of the book (an ISBN it states as an identifier or relation), and from the book's own DOI when that DOI is its ISBN, such as [`10.3239/9783832420369`](https://api.openalex.org/works/W7249446416?select=id,doi,ids); about 3.6 million of the 7.5 million books have at least one. Chapters and other types don't carry it, even when their source record names the book's ISBN. Find a book by any of its ISBNs, in either form, with [`filter=ids.isbn:`](/api/filtering/#isbns). In the [snapshot](/access/snapshot/#how-the-snapshot-differs-from-the-api)'s Parquet files, `ids['isbn']` holds the list as a JSON array string, so parse it; the JSON Lines files carry the list itself.

`arxiv` is the paper's arXiv ID, as the address of its arXiv page without a version: `https://arxiv.org/abs/0704.0028`, or `https://arxiv.org/abs/hep-th/9901001` for a paper from before April 2007. Nearly every work with a copy on arXiv has it (about 3.3 million works), including a journal article matched to its preprint: [W2045831058](https://api.openalex.org/works/W2045831058?select=id,doi,ids) is an article in *Mathematical Research Letters*, and its `ids` hold both the journal's DOI and the arXiv ID. So you can join a list of arXiv papers to OpenAlex on this one key. A work shows at most one arXiv ID. About 10,000 works hold two different arXiv papers; they show the one in the work's own DOI when that is an arXiv DOI, otherwise the first arXiv copy in [`locations`](#locations). Find works by arXiv ID with [`filter=ids.arxiv:`](/api/filtering/#arxiv-ids). Added 22 November 2026.

### `doi`
*String.* The work's DOI — the canonical external ID for works. A work can have more than one DOI (e.g. a preprint DOI and a published DOI); this field holds one, picked by source: a Crossref DOI first (the published version's over a preprint's), then DataCite (a concept DOI over its version DOIs), then a DOI printed on a PubMed, MAG, or repository record, then a DOI registered with mEDRA, the EU Publications Office, KISTI or Airiti. Every DOI-registered copy also shows its own DOI as the [`doi`](/data/locations/#doi) of its location. Why a work can have several: [DOIs](/data/works/dois/).

Filter: `doi:` matches a work whose own `doi` **or** any location's `doi` equals the value, so a secondary DOI (a preprint's, a Zenodo version's) finds the work it belongs to. Short (`10.7717/peerj.4375`) and URL (`https://doi.org/10.7717/peerj.4375`) forms both work, case-insensitively, and up to 100 can be OR-ed with `|`. `doi:!…` excludes works that have the DOI in either place. `has_doi` and `doi_starts_with` check only the work's own `doi`. Don't use `doi_starts_with` to find a publisher's, journal's or repository's works: it misses many and catches others ([why](/data/works/dois/#doi-prefixes-dont-tell-you-the-publisher)).

### `display_name`
*String or null.* The work's title. Identical to [`title`](#title); every entity carries a `display_name`. Null when the work has no title; see [`title`](#title).

### `title`
*String or null.* The title of the work. Identical to [`display_name`](#display_name). Null when no source gives the work a title (an empty or whitespace-only title from a source counts as none): about 525,000 of the ~450M works in all corpora.

Some repositories and journal feeds (OAI-PMH) list several titles for one work. OpenAlex takes the first one listed. Open Journal Systems (OJS) feeds are the exception, because they list English first whatever language the article is in: from records read since 24 December 2026, OpenAlex takes the title in the language the record says the article is in. The other titles go in [`alternate_titles`](#alternate_titles).

### `alternate_titles`
*List of strings.* The work's other titles: most often the same title in a second language, such as the English title of an Arabic or Japanese article, or the reverse. Empty when there are none (most works). About 8.7M works have at least one. At most 5, without the title the work shows as [`title`](#title), repeats, and labels such as "English". They come from, in this order:

1. The second half of a title that a source gave in two languages at once, such as "Quality of life ..." in "Qualidade de vida ... / Quality of life ...".
2. The work's Crossref record: the extra elements of its `title` list and its `original-title`.
3. Its PubMed record: the title in the article's own language, where PubMed shows an English translation.
4. Its DataCite record: translated and alternative titles.
5. The repository or journal feed (OAI-PMH) record the work comes from: its other `dc:title` values.

Search: `search=`, `title.search` and `title_and_abstract.search` (and their `.exact` forms) look in them too, so a work is found by any of its titles. For example, [W3164863413](https://api.openalex.org/works/W3164863413) has an Arabic `title` and its English title in `alternate_titles`, and [`/works?filter=title.search:interactive whiteboard female teachers`](https://api.openalex.org/works?filter=title.search:interactive%20whiteboard%20female%20teachers) finds it.

### `type`
*String.* The work's type (e.g. `article`, `preprint`, `dataset`, `paratext`). Every work has exactly one. See [Work types](/data/work-types/) for the full vocabulary and how the type is assigned.

### `is_traditional`
*Boolean.* True if the work's type is a traditional one, the kinds of works the scholarly record has long counted (articles, books, chapters, theses, conference papers and the like); false for every other type, such as datasets, software and reports. It comes from [`type`](#type), so every work has a value, and it changes only when the type does. Both lists are on [Work types](/data/work-types/#traditional-and-other-works).

Filter: `is_traditional:true` keeps works of the traditional types, and `is_traditional:false` keeps all the others. Group with `group_by=is_traditional`. You can't sort by it.

### `language`
*String.* The language the work is written in, as a lowercase code: the two-letter [ISO 639-1](https://en.wikipedia.org/wiki/List_of_ISO_639-1_codes) code where the language has one (`en`, `zh`), else its three-letter [ISO 639-3](https://en.wikipedia.org/wiki/ISO_639-3) code (`ceb` for Cebuano). We start from the title and the start of the abstract, read with the fastText language identifier (lid.176); when that gives no answer, the work takes the language its source record declares. For a PubMed article whose indexers record a language other than English, that language comes first.

Where we hold the article's text and it is clearly in another language than this gives, the work takes the text's language in two cases: its title (or, for some works, its abstract) is in that language too; or the work read English, has fewer than 50 citations, and its text is in Russian, Ukrainian, Belarusian, Indonesian or Malay. In other cases the file we hold is too often another paper's, so we leave the language alone. Without a text, the value follows the title and abstract. Short titles are easy to misread, so some book chapters and repository records carry the language of the rest of their book, or the one their source declares, instead: a French review whose title is the German name of the book it covers is French. The value is unset when nothing gives a language.

A record with no abstract that is a specimen (a DataCite "Digital Specimen" or "Specimen") or whose title is only a web address gets no detected language. Support can correct a work's language through a [curation](/data/curations/). See [Languages](/data/languages/).

### `publication_date`
*String.* The day the work was published, as an [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) date: when it was first made public, never when its DOI was registered or its content was collected. How a work's date is chosen, the corrections OpenAlex makes and the dates it refuses: [Dates](/data/works/dates/). Where several dates exist, OpenAlex usually picks the earliest electronic-publication date. For a work with a Crossref record, that is the earliest publication date the publisher states in it (issued, published online, published in print, posted or approved), so an article published online in one year and in a print issue the next takes the online date. The day the DOI was registered counts only when the record states no online or posted date: it then stands in for when the work went online, as for publishers that deposit only a print date. A date that is wrong in the publisher's record is fixed there, and OpenAlex follows. Applies to the [`primary_location`](#primary_location) version; other [`locations`](#locations) may be earlier. When a record gives only a year, or a year and a month, OpenAlex fills in the rest with the first (`2000-01-01`, `2000-03-01`); [`publication_date_precision`](#publication_date_precision) says how much of the date the record states.

### `publication_date_precision`
*String.* How much of [`publication_date`](#publication_date) the work's record states: `day`, `month` or `year`, or `null` when we can't tell. `publication_date` is always a full date, so where a record gives less, OpenAlex fills in the rest with the first: with `year`, the month and day shown are placeholders (`2000-01-01` means some time in 2000); with `month`, the day is (`2000-03-01` means March 2000). About a third of works are dated 1 January, most of them because their record gives only the year.

- `day`: the record states the day. Some publishers give the 1st of a month or 1 January as an issue date; OpenAlex reports what the record states and doesn't second-guess it.
- `month`: the day (`01`) is a placeholder.
- `year`: the month and day (`01-01`) are placeholders.
- `null`: the work has no publication date, or its date falls on the 1st of a month and the record it came from had already filled the date in before it reached OpenAlex, so we can't tell. That's the case for dates from Microsoft Academic Graph (MAG), and for full dates on the 1st from repositories whose dates fall on the 1st far more often than chance.

It doesn't change `publication_date`, `publication_year`, or any date filter or sort. Adding it didn't change any work's `updated_date`: if you sync works by `updated_date`, existing works carry it once you reload them from a [snapshot](/access/snapshot/) (the daily snapshot now, the free public one from its 13 January 2027 release), and new and changed works carry it as usual. Added 1 December 2026.

Filter: `publication_date_precision:day` keeps works dated to the day (for studies by exact date), `publication_date_precision:day|month` keeps works dated at least to the month ([works from January 2024, for monthly counts](https://api.openalex.org/works?filter=publication_date_precision:day|month,from_publication_date:2024-01-01,to_publication_date:2024-01-31)), `publication_date_precision:!year` leaves out year-only dates, and `publication_date_precision:null` finds the works where we can't tell. Group with `group_by=publication_date_precision`; works where we can't tell are in the `unknown` group, which shows when you add `:include_unknown` ([`group_by=publication_date_precision:include_unknown`](https://api.openalex.org/works?group_by=publication_date_precision:include_unknown)).

### `publication_year`
*Integer.* The year the work was published: the year of [`publication_date`](#publication_date). See [Dates](/data/works/dates/).

### `biblio`
*Object.* Old-style bibliographic pointers, mostly useful in citation contexts. All strings (values like "Spring" or "Inside cover" turn up): `volume`, `issue`, `first_page`, `last_page`. When a publisher numbers its articles instead of printing page numbers, `first_page` holds the article number (`e70493`, `094517`, `giab008`) and `last_page` is empty. When the only page a source gives is where the work starts (a Crossref record with `"page": "201"`, and no PubMed record or publisher page giving an end), `first_page` is `201` and `last_page` is empty: read it as "201-", start known, end unknown. We don't repeat the start page as a last page no source gave. `biblio.volume` is the volume's number as printed in a citation. It stays in the record, but filtering, sorting or grouping by it is no longer supported: it isn't listed in [`/properties/works`](https://api.openalex.org/properties/works), and requests that use it still run for now but may stop. The book or proceedings volume itself is one of the work's [`parent_works`](#parent_works).

### `parent_works`
*List.* The works this work is part of: a chapter's book, a figure's paper, a file's dataset. Each entry is a dehydrated work (`id`, `display_name`) plus `link_type`, the kind of link, one of the three part-of [link types](/data/link-types/#subworks-components-and-data-series): `subwork` (a work in its own right inside a larger one, such as a chapter in an edited book), `component` (a piece that depends on its whole, such as a figure, data file or front matter) or `data-series`. For example, a chapter has `[{"id": "https://openalex.org/W3109397498", "display_name": "Routledge Handbook of Critical Indigenous Studies", "link_type": "subwork"}]`. Until 7 December 2026 the values were `volume`, `component`, `data-series` and `part`, and the field was also served as `relationship` ([Deprecations](/api/deprecations/#part-of-link-types-subwork-component-and-data-series)). Empty when the work isn't part of another work, or no link was found. Only part-of links are here: a preprint and its article are one work, and a paper's cited works are its [`referenced_works`](#referenced_works).

The links come from the records themselves. A chapter, section or reference entry gets its book when the chapter's Crossref record and the book's agree on an ISBN, or the chapter's DOI extends the book's. A DataCite record gets a parent when it declares `IsPartOf` another DOI that is also a work. A site curator can also add a link no record declares, or take one away, through a [curation](/data/curations/). A work can have several parents, up to 10. Links that can't be a hierarchy are left out: a record that claims more than 10 parents, two records that each claim to be part of the other, and chains more than 10 levels deep.

Filter: `parent_works.id:W3109397498` lists a book's parts, `has_parent_work:true` keeps works that are part of another, and `parent_works.link_type:component` keeps one kind of link. Group with `group_by=parent_works.link_type` or `group_by=parent_works.id`. A work with a `component` or `data-series` link and no `subwork` link is left out of the default view, and these filters bring it back ([Components of other works](/data/works/corpus/#components-of-other-works-are-left-out-too)). See [Parent and child works](/data/link-types/#parent-and-child-works). `parent_works` replaced the `volume` field on 14 November 2026 ([Deprecations](/api/deprecations/#volume-on-works)).

### `lineage`
*List.* OpenAlex IDs of this work, then its ancestors, nearest first: its parents, then their parents, and so on. A work's own ID is always first, so a work with no parent has a `lineage` of just itself. It works like [`lineage` on institutions](/data/institutions/#lineage): the filter `lineage:W3109397498` returns that work and everything under it, at any depth.

### `child_works_count`
*Integer.* How many works name this work as one of their [`parent_works`](#parent_works): a book's chapters, a paper's figures. Direct children only. List them with `parent_works.id:<this work's ID>`. Filter and sort by it, e.g. `child_works_count:>100`.

### `abstract_inverted_index`
*Object.* The abstract as an [inverted index](https://en.wikipedia.org/wiki/Inverted_index) — each word mapped to its positions. OpenAlex does not ship plaintext abstracts for legal reasons; reconstruct the abstract from the index. When a preprint and its published version are one work, this is the published version's abstract, from its Crossref or PubMed record, unless that record holds only a fragment. Newer works are more likely to have one (about two thirds of 2022 works vs. about a third of pre-2000 works). Abstracts come from diverse sources, sometimes text-mined from the fulltext, so one can occasionally carry trailing text that isn't part of the abstract (section headings, keywords); [file a ticket](https://openalex.org/contact) if you spot this on a work.

```json
{ "abstract_inverted_index": { "Despite": [0], "growing": [1], "interest": [2], "in": [3, 57, 73] } }
```

### `authorships`
*List.* [Authorship](/data/authorships/) objects, each pairing an author with their institution(s) and role on the work. In a list of works, each work shows its first 100; the single-work endpoint (`/works/{id}`) and the snapshot show all of them, up to 5,000. See [How many authors a work shows](/data/authorships/#how-many-authors-a-work-shows). Filter by the region or city of the authors' institutions with `authorships.institutions.geo.region` and `authorships.institutions.geo.city` (looked up at query time).

### `is_authors_truncated`
*Boolean.* In a list of works, `true` when [`authorships`](#authorships) holds only the work's first 100 authors, `false` when it holds them all. For the full list, fetch the single work (`/works/{id}`), which leaves this key out. Filter with `authors_count:>100`.

### `corresponding_author_ids`
*List.* OpenAlex IDs of authors whose authorship has `is_corresponding: true`.

### `corresponding_institution_ids`
*List.* OpenAlex IDs of institutions attached to a corresponding author's authorship. When no author is marked corresponding, but every author has an affiliation string matched to an institution and they all share one institution, it holds that one institution, and [`corresponding_author_ids`](#corresponding_author_ids) stays empty (we know where, not who). About 1 work in 10 gets its value this way.

### `countries_distinct_count`
*Integer.* Number of distinct author country codes across the work's authorships.

### `institutions_distinct_count`
*Integer.* Number of distinct institutions across the work's authorships.

### `institutions`
*List.* Empty on every work for now (`[]`). It is reserved for [institutions](/data/institutions/) linked to the work as a whole rather than through an author (such as a dataset's hosting organization), and nothing fills it yet. The institutions of a work's authors are in [`authorships`](#authorships)`[].institutions`; [`institutions_distinct_count`](#institutions_distinct_count) counts them, and the filter `institutions.id` (the same as `authorships.institutions.id`) finds works by them.

### `primary_location`
*Object.* The [location](/data/locations/) holding the best (closest to the [version of record](https://en.wikipedia.org/wiki/Version_of_record)) copy — for a journal article, the published full text at the publisher's DOI URL. See [Locations](/data/locations/) for the object shape. Its dehydrated `source` carries the source's list memberships, so you can narrow works to journals on an external list: `primary_location.source.listed_in:doyens` (see [`listed_in`](/data/sources/attributes/#listed_in) for the list ids; the same key works under `locations.` and `best_oa_location.`). Filter/group_by. You can also filter by attributes of the primary source and its publisher that the work doesn't store, looked up at query time: `primary_location.source.country_code`, `.is_global_south`, `.is_ojs`, `.is_high_oa_rate`, `.is_preprint_repository`, `.summary_stats.h_index`, `.summary_stats.2yr_mean_citedness`, and `primary_location.source.host_organization.country_code` (see [Filter by a related entity's attributes](/api/filtering/#filter-by-a-related-entitys-attributes)).

### `locations`
*List.* Every unique place this work lives, each a [location](/data/locations/) object. In a list of works (filter, search and sample results), each work shows its first 100 locations; the single-work endpoint (`/works/{id}`) and the snapshot show all of them. Filters and group_bys on `locations.*`, `repository` and `doi` look through every location, so a work can match on one its list entry doesn't show. See [Works with many locations](/data/locations/#works-with-many-locations).

### `locations_count`
*Integer.* The number of [`locations`](#locations): all of them, including in a list of works that shows only the first 100.

### `best_oa_location`
*Object.* The best openly available [location](/data/locations/), or null if none: the first open copy when the work's locations are sorted Crossref records first, then by version (`publishedVersion`, `acceptedVersion`, `submittedVersion`) with a PDF link before none, then by repository (Europe PMC, PubMed Central, arXiv, `.edu` sites, the rest), then publisher-hosted before repository-hosted. The full order and its two adjustments: [The best OA location](/data/works/open-access/#the-best-oa-location).

### `open_access`
*Object.* The work's access status, an `OpenAccess` object:

- **`is_oa`** *(Boolean)* — true if a free-to-read full text exists somewhere (OpenAlex uses a broad definition: readable without paying or logging in).
- **`oa_status`** *(String)* — one of `diamond`, `gold`, `green`, `hybrid`, `bronze`, or `closed`. The bronze-vs-gold distinction depends on the journal's openness — see [Sources](/data/sources/#about). For now, an open Crossref record with no journal is `gold` too ([why](/data/works/open-access/#oa-statuses)).
- **`oa_url`** *(String)* — the best OA URL (closest to the version of record); may be a PDF or a landing page.
- **`any_repository_has_fulltext`** *(Boolean)* — true if any location is both OA and hosted by a repository. Surfaces "shadowed green" OA that `oa_status` hides once a publisher-hosted copy exists.

See [Open access](/data/works/open-access/) for how these fields combine.

### `apc_list`
*Object.* The work's list-price [article processing charge](https://en.wikipedia.org/wiki/Article_processing_charge) as advertised by the journal (`value`, `currency`, `value_usd`): the journal's price in the work's publication year when the source has one in [`apc_usd_by_year`](/data/sources/attributes/#apc_usd_by_year), otherwise today's list price. The listed price, not necessarily what was paid. Null when the journal has no list price on record. A fully-OA journal with no price on record (null or zero) makes its works [`diamond`](/data/works/open-access/#oa-statuses): "no fee on record", which is not always a journal that charges nothing.

### `apc_paid`
*Object.* OpenAlex's best *estimate* of the APC actually paid (`value`, `currency`, `value_usd`): the article's own charge from [OpenAPC](https://openapc.net/) when OpenAPC has it (then always in EUR), otherwise the list price for gold and hybrid works. Conference abstracts, peer reviews, errata, paratext (covers, issue information, editorial boards) and retraction notices carry no estimate: journals don't charge an article fee for them, so they have `apc_paid` only when OpenAPC lists them. Their [`apc_list`](#apc_list) still shows the journal's price. No field says which of the two a value came from, so you can't filter to OpenAPC values only.

### `primary_topic`
*Object.* The top-ranked [topic](/data/topics/) for the work, with its `subfield`, `field`, and `domain`. Same as the first entry in [`topics`](#topics). `null` when the work has no topic (the classifier found it not classifiable, or it has no title or abstract). See [how topics are assigned](/data/topics/#assigning-topics-to-works).

### `topics`
*List.* The work's three most likely [topics](/data/topics/), best first, each with a `score` and its subfield/field/domain; empty when the work has no topic. `score` is the classifier's calibrated probability that the topic is the work's main one, so the 2nd and 3rd scores are often close to 0.

### `keywords`
*List.* Short phrases saying what the work is about ([keywords](/data/keywords/)), in the order the tagging model named them (not sorted by `score`), each with a `score`: the tagging model's confidence, from 0 to 1. Empty when the record says nothing about its subject.

### `concepts`
*List.* Legacy [concept](/data/concepts/) tags with a `score`. Concepts are a superseded classification retained for continuity; [`topics`](#topics) are the current primary classification. Ancestors of assigned concepts are also included, so you may see low or zero scores.

### `sustainable_development_goals`
*List.* The UN's [17 Sustainable Development Goals](https://sdgs.un.org/goals) the work addresses, as objects (`id`, `display_name`, `score`), tagged by a [classifier OpenAlex trained](/data/sdgs/#about) on language-model judgments of titles and abstracts. Every goal with a `score` of 0.4 or above is shown. `score` is the classifier's confidence from 0 to 1, not a probability: tags scored about 0.4 to 0.7 were right roughly half the time when checked, tags above 0.9 about 8 times in 10. Until October 2026 this field came from the Aurora classifier; see [SDGs](/data/sdgs/#about) for the switch.

### `study_designs`
*List.* How the research inside the work was done, as [study design](/data/study-designs/) objects (`id`, `display_name`): Randomized Controlled Trial, Clinical Trial, Observational Study, Case Report, Systematic Review, Meta-Analysis or Study Protocol. A work can have several, and parents are included: every randomized controlled trial is also a clinical trial, and every meta-analysis is also a systematic review. Every value comes from automated tagging of the title and abstract, held to at least 99% precision for randomized controlled trials and at least 95% for every other value; PubMed's own tags are not copied. Only works with an abstract and a research-carrying type are tagged, so an empty list means "not tagged, or none of these seven", never "not a study". Publication formats (editorial, letter, review, guideline) are in [`type`](#type), not here. Filter with `study_designs.id:randomized-controlled-trial`; group by `study_designs.id`.

### `mesh`
*List.* [MeSH](https://www.nlm.nih.gov/mesh/meshhome.html) tag objects. Present only for works sourced from [PubMed](https://pubmed.ncbi.nlm.nih.gov/); an empty list otherwise.

### `cited_by_count`
*Integer.* The number of works that cite this work — the count of successful reference matches pointing at it (see [Citations and references](/data/works/citations/#citations-and-references)). Citing works from every corpus count, the [expansion corpus](/data/works/corpus/) and [pulled works](/data/works/pulled/) included, so the default [`filter=cites:`](#cited_by_api_url) list, which shows neither, is usually shorter: [W2741809807](https://api.openalex.org/works/W2741809807?select=id,cited_by_count) counts 1,845 citing works, and [its default list](https://api.openalex.org/works?filter=cites:W2741809807) shows 1,719 (December 2026).

A work's hidden pieces count as part of the work they belong to, once. Hidden pieces are works with a `component` or `data-series` link in [`parent_works`](#parent_works) and no `subwork` link, such as supplementary files, figures and front or back matter; lists [leave them out by default](/data/works/corpus/#components-of-other-works-are-left-out-too). So a paper and its five supplementary files that all cite this work count as one citing work, and a reference that only a piece makes counts once, for the work it belongs to, in that work's year. [`counts_by_year`](#counts_by_year) and [`fwci`](#fwci) count the same way. This is why `filter=cites:` with `corpus=all` can list more works than `cited_by_count` counts. Citing datasets, and citing works dated after the current year, don't count. From 8 December 2026; before, each piece counted as a citing work of its own, and about 6.9M works read higher.

A citing work with no publication year counts in `cited_by_count`. It does not count in [`counts_by_year`](#counts_by_year) or [`fwci`](#fwci), which file each citation under the citing work's year, so the years of `counts_by_year` can add up to less than `cited_by_count`. From 10 December 2026; before, these citations were left out of `cited_by_count` too, and about 6.3M works read lower than their `cites:` list, most by one.

### `reviewed_by_count`
*Integer.* The number of works that review this work: peer reviews, preprint reviews, expert recommendations and book reviews linked to it by a [`review` link](/data/link-types/#reviews). It doesn't matter who wrote the review, so an author's own audit of the work counts. An author's reply to a review counts on that review, not on the paper. 0 when nothing reviews it. List the reviews with [`/links?filter=target:<this work's ID>,link_type:review`](/data/links/). Filter and sort by it, e.g. `reviewed_by_count:>0` for works that have at least one review. It counts linked reviews; it is not a mark of quality, and publishers differ in how many records they mint per review. It changes the work's `updated_date` when it changes, as `cited_by_count` does.

### `cited_by_api_url`
*String.* The API query for the works that cite this work: `https://api.openalex.org/works?filter=cites:` followed by the work's ID. Following it lists the citing works in the API's default view; add `corpus=all` to include the [expansion corpus](/data/works/corpus/) too, and `include_pulled=true` for pulled works. Available only through the API, not in the [snapshot](/access/snapshot/), where you can build it from [`id`](#id).

### `counts_by_year`
*List.* [`cited_by_count`](#cited_by_count) for each year from 2012 on, binned by the citing work's year (years with zero citations omitted; citations from before 2012 excluded). See [Common attributes](/data/common-attributes/#counts_by_year), including why it can drift from a live count.

### `cited_by_percentile_year`
*Object.* The percentile rank of this work's citation count against other works from the same year, as a `min`/`max` range: `min` is the share of that year's works with fewer citations, `max` the share with at most as many. The year's works are the [core corpus](/data/works/corpus/), what a works list returns by default. To get the top 10% of each year, filter `cited_by_percentile_year.min:90-100`. Works with no citations or no publication year read `null`, so the default order of a works list (highest `max` first) puts them after every cited work. From 30 November 2026; before, a work's citations in each year were ranked against every work that existed that year, so no work read below 85 and about 23M cited works read `null`.

### `fwci`
*Float.* The [Field-Weighted Citation Impact](/data/works/citations/#field-weighted-citation-impact): citations received divided by citations expected for works of the same type, year, and subfield. 1.0 is world average. Only five types get one: `article`, `review`, `book`, `book-chapter` and `conference-paper`, and only when the work has a publication year and a [`primary_topic`](#primary_topic); every other work reads `null` (preprints, letters, editorials, datasets and dissertations included).

**How fresh.** Recomputed every night for every work, along with [`citation_normalized_percentile`](#citation_normalized_percentile) and [`cited_by_percentile_year`](#cited_by_percentile_year). The [snapshot](/access/snapshot/) carries each night's exact values. A change to these values alone doesn't move [`updated_date`](#updated_date), so a copy synced from `updated_date` partitions keeps them current by [reading just these columns each day](/access/sync/#keeping-fwci-and-the-percentiles-current). The API (lists, filters, sorts, group-bys and single-work requests) carries them to within 1% of the night's `fwci`, 0.01 of the percentile `value` and 1 point of `cited_by_percentile_year`: a work that moves further is updated the morning after the night. After a night that shifts many works at once, the search results can take a day or two to catch up.

### `citation_normalized_percentile`
*Object.* The same information as [`fwci`](#fwci) expressed as a percentile (`value`, `is_in_top_1_percent`, `is_in_top_10_percent`). `value` is the share of works of the same type, publication year and subfield with fewer citations in the FWCI window (the publication year plus the three following years). Works with the same count share one value, so a work with no citations in that window reads 0 and is never in the top 10% or top 1% (from 10 November 2026; before, tied works were spread out by work ID, and about 1.7M uncited works read top 10%). Recomputed every night; a change in `value` alone does not move [`updated_date`](#updated_date), a change in either flag does (from 30 October 2026).

### `referenced_works`
*List.* OpenAlex IDs of the works this work cites (this work ➞ others). See [Citations and references](/data/works/citations/#citations-and-references). Each reference line behind them, matched or not, is at [`/works/{id}/references`](/data/works/references/).

### `referenced_works_count`
*Integer.* The length of [`referenced_works`](#referenced_works).

### `related_works`
*List.* OpenAlex IDs of up to 10 works closest in meaning to this one: the nearest neighbours of its title, abstract and venue among the [embeddings](/api/searching/#semantic-search) of every titled work. Paratext, errata, retractions, reviews and retracted works are never listed, nor works with this work's own title. A list is shorter, or empty, when too few works qualify (common for generic titles such as "Preface"). Recomputed for every work in October 2026; until then this was a list of recent papers sharing the most topics with this one. That recomputation did not move [`updated_date`](#updated_date): if you keep a copy current by `updated_date`, reload `related_works` once from a full snapshot made after 28 October 2026, or from the API. New works get their list the day after they are added, and their `updated_date` moves when it lands.

### `funders`
*List.* Dehydrated [funder](/data/funders/) objects for this work. Replaces the removed `grants` property. Filter on `funders.id`, or by the funder's country with `funders.country_code` (looked up at query time).

### `awards`
*List.* [Award](/data/awards/)/grant objects (`id`, `display_name`, `funder_award_id`, `funder_id`, `funder_display_name`) linking the work to specific grants. An award's DOI is on the [award](/data/awards/#doi) itself. Replaces the removed `grants` property.

### `has_content`
*Object.* Whether downloadable full text exists in each format: `pdf` (Boolean) and `grobid_xml` (Boolean, TEI XML). More than [70 million works](https://api.openalex.org/works?filter=has_content.pdf:true) have `has_content.pdf: true`. See [Fulltext](/access/fulltext/).

### `has_fulltext`
*Boolean.* True if OpenAlex holds the work's full text for searching, so `fulltext.search` can match it. This is not the same as a downloadable file: about [2.4M works](https://api.openalex.org/works?filter=has_fulltext:true,has_content.pdf:false) have searchable text but no PDF in [`has_content`](#has_content), and about [2.8M](https://api.openalex.org/works?filter=has_fulltext:false,has_content.pdf:true) have a PDF whose text isn't searchable yet. To find works you can download, filter `has_content.pdf:true`.

### `content_urls`
*Object.* URLs for downloading full-text content, present when [`has_content`](#has_content) indicates the format is available: `pdf` and `grobid_xml`, each a URL under `content.openalex.org` (or null). Fetching requires your API key (a free one is fine); each download is metered against your usage, and the free daily allowance covers a batch of them (see [Example costs](/access/example-costs/)). Available only through the API, not in the [snapshot](/access/snapshot/).

### `is_retracted`
*Boolean.* True if the work is known to be retracted: the [Retraction Watch database](https://doi.org/10.13003/c23rw1d9) lists its DOI as a retracted paper (and not as reinstated), or Crossref or PubMed records a retraction of it, or its title starts "Retracted". A work Retraction Watch lists only as retracted and replaced is not flagged, because the corrected version stands, unless its own title starts "Retracted:" or it is a Cochrane review. We read Retraction Watch every day, as Crossref publishes it, so a retraction added there usually shows here the next day. A retracted paper with no DOI is flagged only through Crossref, PubMed or its title. Where these sources are wrong about one work, our curators correct it with a [curation](/data/curations/), which wins over them. Retracted works are also [pulled](#is_pulled), except a retract-and-replace and a Cochrane review withdrawn as out of date, so works lists leave them out unless you add `include_pulled=true`; a filter on `is_retracted` brings them back. See [Pulled works](/data/works/pulled/).

### `is_pulled`
*Boolean.* True if the work's publisher, host or authors retracted, withdrew or removed it: every retracted work (except a retract-and-replace and a Cochrane review withdrawn as out of date), plus works their publisher's Crossref record withdraws or removes and preprints or repository records their host stamps withdrawn or removed. Pulled works are left out of works lists, searches and counts unless you add `include_pulled=true`; a filter on `is_pulled`, `is_retracted`, `pull_notice_works.link_type` or `pull_notice_works.id` brings them back too. Looking a work up by ID always shows it. Its retraction, withdrawal or removal notices, where OpenAlex holds them, are in [`pull_notice_works`](#pull_notice_works). See [Pulled works](/data/works/pulled/).

### `pull_notice_works`
*List.* The notices that retracted, withdrew or removed this work, oldest first. Each entry is a dehydrated work (`id`, `display_name`) plus `link_type`, the kind of notice, one of the three pull notice [link types](/data/link-types/#pull-notices-retraction-withdrawal-and-removal): `retraction`, `withdrawal` or `removal`. It is shaped like [`parent_works`](#parent_works). For example, Wakefield's 1998 MMR paper, [W2117847125](https://api.openalex.org/works/W2117847125), has `[{"id": "https://openalex.org/W4245876183", "display_name": "Retraction\u2014Ileal-lymphoid-nodular hyperplasia, ...", "link_type": "retraction"}]`, The Lancet's 2010 retraction notice.

Empty (`[]`) when OpenAlex holds no such notice for the work, which means we hold none, not that none exists. About 62,000 works have at least one; coverage, and why a few works list a notice and are not pulled, are on [Pulled works › Pull notices](/data/works/pulled/#pull-notices). The same links are on [`/links`](/data/links/), with the notice as `origin` and this work as `target`.

Filter: `pull_notice_works.link_type:retraction` keeps works with a retraction notice, and `pull_notice_works.id:W4245876183` lists the works one notice pulls. Either filter brings pulled works back, as a filter on `is_pulled` does.

### `has_ai_disclosure`
*Boolean.* True if the work itself says AI helped make it, even if only to fix grammar. False means we found no such statement, not that no AI was used. Filter or `group_by` on it; to compare groups of works, count only works with full text published from 2023 on. See [AI disclosures](/data/works/ai-disclosures/).

### `ai_disclosure`
*String.* The work's own [AI disclosure](/data/works/ai-disclosures/), word for word, up to its first 100 words, then "…". Null when [`has_ai_disclosure`](#has_ai_disclosure) is false, and when the text we hold is too garbled to quote.

### `is_paratext` *(deprecated)*
*Boolean.* True if the work is [paratext](/data/work-types/) (covers, tables of contents, mastheads, and similar). Now derived directly from `type` — true exactly when `type` is `paratext`. Filter with `type:paratext` instead.

### `is_xpac`
*Boolean.* True if the work belongs to the [expansion corpus](/data/works/corpus/) — the ~118M works added in the Walden update (primarily datasets and single-repository records), formerly called "XPAC" (Expansion Pack). Data quality is lower but improving, and the set is static: no works have been added to it since the cutover. Expansion works are excluded from API results by default; include them with `corpus=all`. See [Expansion corpus](/data/works/corpus/) for core/expansion/all and the deprecated legacy controls.

### `indexed_in`
*List.* The [indexes](/data/indexes/) this work is indexed in. Possible values: `arxiv`, `crossref`, `datacite`, `doaj`, `pubmed`, and the smaller DOI registration agencies `medra` (mEDRA), `kisti` (KISTI), `op` (the EU Publications Office) and `airiti` (Airiti); [count them](https://api.openalex.org/works?group_by=indexed_in&corpus=all). `doaj` is the article-level DOAJ attribute: it means DOAJ's article index holds a record of this work. DOAJ also has a journal list, and OpenAlex has a separate journal-level attribute for it: [`is_in_doaj`](/data/sources/attributes/#is_in_doaj) on the source (`primary_location.source.is_in_doaj` as a works filter). A work in a DOAJ journal lacks `indexed_in:doaj` when DOAJ's article index holds no record of that article; see [DOAJ: journal list and article index](/data/indexes/#doaj-journal-list-and-article-index).

### `created_date`
*String.* The date the work was added to OpenAlex (`YYYY-MM-DDTHH:MM:SS`; only the day is recorded, so the time is always `00:00:00`). It never moves later: a work whose record is rebuilt keeps the earliest date OpenAlex served it with. Many older works show `2016-06-24`, the Microsoft Academic Graph load date. Restoring these dates in October 2026 did not move [`updated_date`](#updated_date) for 213.7 million works: if you keep a copy current by `updated_date`, reload `created_date` once from a full snapshot made after 28 October 2026. See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* The [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) UTC timestamp of the last change to the work object, including citation-count increases. It does not move when only [`fwci`](#fwci), the percentile `value` or [`cited_by_percentile_year`](#cited_by_percentile_year) change (recomputed every night). See [Common attributes](/data/common-attributes/#updated_date).

### Deprecated fields
- **`host_venue`** and **`alternate_host_venues`** — removed; use [`primary_location`](#primary_location) and [`locations`](#locations). Filtering or grouping on them errors.
- **`grants`** — removed; use [`funders`](#funders) and [`awards`](#awards).
- **`concepts`** — superseded by [`topics`](#topics) (still present; see above).
