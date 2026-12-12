---
title: "Overview"
updated: 2026-12-12
description: "What a source is, where sources come from, and how OpenAlex builds them and judges journal quality and open access."
tags: ["reference"]
source_id: "24347057529623"
source_url: "https://help.openalex.org/hc/en-us/articles/24347057529623-Sources-in-OpenAlex"
source_updated: "2024-07-26"
entity:
  example: "S137773608"
  api: "sources"
  linksTo:
    - "locations"
    - "publishers"
    - "indexes"
---
A **source** is a venue where [works](/data/works/) appear: a journal, a conference proceedings series, a preprint or institutional repository, an ebook platform, or a book series. Sources are how OpenAlex connects works to the places that host them — every work links to one or more sources through its [locations](/data/locations/), and each source aggregates the works it published. OpenAlex tracks about 294,000 sources, about 277,000 of them with works; a source's OpenAlex ID looks like `S137773608`, and you can fetch one at [`api.openalex.org/sources/S137773608`](https://api.openalex.org/sources/S137773608).

This page covers where sources come from and the judgment calls behind them. [Repositories](/data/sources/repositories/) covers how repository content gets harvested and matched, and [Attributes](/data/sources/attributes/) is the dictionary of every attribute on a source object.

## About

### Where sources come from

Sources are drawn from the [works](/data/works/) that flow into OpenAlex: as records arrive from [Crossref](https://www.crossref.org/), the [Microsoft Academic Graph (MAG)](https://en.wikipedia.org/wiki/Microsoft_Academic), DataCite, PubMed, repositories, and other feeds, the venues they name become sources. A source is identified primarily by its [ISSN](https://en.wikipedia.org/wiki/International_Standard_Serial_Number) — OpenAlex groups every ISSN that shares an [`issn_l`](/data/sources/attributes/#issn_l) (linking ISSN) into a single source — with additional sources coming from repository and platform registries that have no ISSN. Each source is attached to the [publisher](/data/publishers/) that runs it via [`host_organization`](/data/sources/attributes/#host_organization).

### Source types

Every source carries exactly one [`type`](/data/sources/attributes/#type), assigned from its metadata and behavior. The vocabulary (see [Source types](/data/source-types/)):

| Type | What it is | Rough count |
|---|---|---|
| `journal` | Peer-reviewed serials — the large majority of sources | ~230,000 |
| `ebook platform` | Book-hosting platforms | ~25,000 |
| `conference` | Conference series | ~22,000 |
| `book series` | Serial book publications | ~8,800 |
| `repository` | OA repositories like [arXiv](https://arxiv.org/) or institutional repositories | ~7,400 |
| `other` / `metadata` | Everything else, and metadata-only sources | ~150 |

Live counts: [`/sources?group_by=type`](https://api.openalex.org/sources?group_by=type).

Repository sources behave differently enough from journals — harvesting, matching, and why their work counts can look small — that they get their own page: [Repositories](/data/sources/repositories/).

### Books and conferences: the series is the source

A source is always the **series**: the stable thing that keeps publishing over the years. A journal is the familiar case. Books and conferences follow the same shape, so a single book or a single year's conference is never a source of its own. It is a **volume** of its series, the way an issue is part of a journal.

| What you're looking at | Its source | Source type |
|---|---|---|
| An article in *Nature* | *Nature* | `journal` |
| A preprint on arXiv | arXiv | `repository` |
| A chapter in a book that belongs to a book series | the book series, e.g. [*Methods in Molecular Biology*](https://api.openalex.org/sources/S4210172139) | `book series` |
| A chapter in a standalone book, or a whole monograph | the publisher's ebook platform, e.g. [Routledge eBooks](https://api.openalex.org/sources/S4306463855) | `ebook platform` |
| A paper at ICASSP 2026 | the conference series, IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP) | `conference` |
| A conference paper published in Lecture Notes in Computer Science | [*Lecture Notes in Computer Science*](https://api.openalex.org/sources/S106296714) | `book series` |
| A standard, such as an ASTM test method | the standards body's collection, e.g. [ASTM Standards](https://api.openalex.org/sources/S7407122197) | `other` |
| A news article on The Conversation | [The Conversation](https://api.openalex.org/sources/S2764582943) | `other` |

Some details:

- **An ebook platform works like a very large journal of books.** It holds a publisher's books that aren't in a series. Its [`host_organization`](/data/sources/attributes/#host_organization) is the imprint that publishes the books (Routledge eBooks belongs to Routledge), not the imprint's parent company.
- **A book is still a [work](/data/works/)** of type `book`, with its own DOI, authors and citations. It just isn't a source. Books in a series reach their series through the series' ISSN.
- **A conference is its series, not its edition.** ICASSP 2025 and ICASSP 2026 papers share one source, so the series' metrics cover all its years. The edition appears only as the paper's publication year. Many conferences register their own proceedings with an ISSN, as NeurIPS and ICRA do. Those records are typed `conference`, not `journal`.
- **When proceedings are published inside a general series with an ISSN** (Lecture Notes in Computer Science, Proceedings of SPIE, Journal of Physics: Conference Series), the ISSN wins: the paper's source is that series, and the conference itself doesn't appear as a source.
- **Standards and news articles follow the book rule: the publisher's collection is the source.** A standard belongs to no series, so its source is the collection its standards body publishes, such as BSI Standards, DIN Standards or USP-NF. An article from a news outlet like The Conversation goes on the outlet itself. These sources are typed `other`.
- **Volume and issue numbers** are fields on the work ([`biblio`](/data/works/attributes/#biblio)), not entities. A chapter's book is one of the chapter's [`parent_works`](/data/works/attributes/#parent_works), a work; filter `parent_works.id` lists a book's chapters and other parts. OpenAlex doesn't yet record which edition of a conference a paper came from.

### No quality bar, by design

OpenAlex deliberately does not impose a quality bar on which sources it indexes — its inclusion criteria are more like arXiv than Web of Science. There are good reasons to index everything: "lower-quality" sources are useful as objects of study; sources that are inadequate for one purpose are ideal for another (grey literature, regional literature, early-career work); low-power studies aggregate into high-power meta-analyses; and excellent work is too often excluded from traditional indexes merely for being non-English or from the Global South. Most importantly, "lower-quality" content can always be *filtered out* if it's included — it can't be added back if it's not.

**Predatory journals** are handled the same way. There is no authoritative list of them, the lists change constantly, and the definition itself is contested — from faked peer review (obviously problematic) to any publisher that inflates accepted volume for revenue (a practice common even at "reputable" sources). Rather than maintain a deny list and play cat-and-mouse with bad actors who can simply rebrand, OpenAlex indexes everything and lets analysts narrow down.

### Hijacked journals

One case is about identity, not quality. When someone steals a journal's name and publishes a copy of it without the owners, the copy gets its own source, "<Journal> (suspected hijacked)", flagged [`is_suspected_hijacked`](/data/sources/attributes/#is_suspected_hijacked), and its works move there. The real journal keeps its own record and works. A journal that was sold is not hijacked: it stays one source, whoever runs it now.

### Allow lists

OpenAlex prefers **allow lists** (curated lists of trusted sources) over deny lists: they're more transparent, easier to maintain, and a more robust foundation for retrieval. Two membership flags let you narrow to trusted sources:

- [`is_in_doaj`](/data/sources/attributes/#is_in_doaj) — the source is on the journal list of the [Directory of Open Access Journals](https://doaj.org/) (DOAJ), which vets the legitimacy of fully-OA journals. About 23,700 sources. This is the journal-level DOAJ attribute; whether DOAJ's article index holds a record of a single work is a different one, `indexed_in:doaj` on the work (see [DOAJ: journal list and article index](/data/source-lists/#doaj-journal-list-and-article-index)).
- [`is_core`](/data/sources/attributes/#is_core) — the source is on the [CWTS Core sources list](https://doi.org/10.5281/zenodo.23890190). About 40,000 sources (2026 edition, from the OpenAlex snapshot of 31 August 2026).

The general form is [`listed_in`](/data/sources/attributes/#listed_in): the external source lists a source appears on, by list id (`doaj`, `cwts-core`, `medline`, `jufo-3` and many more: national research-evaluation lists, regional indexes, discipline rankings). It's deliberately non-normative: OpenAlex records *that* a list includes a source, not whether the list is right. Filter works with `primary_location.source.listed_in:doyens`, or sources with `listed_in:doyens`.

We keep adding lists, so the docs don't name them all. See every list OpenAlex carries, with its maintainer, scope, loaded edition and counts, at [openalex.org/source-lists](https://openalex.org/source-lists) or [`api.openalex.org/source-lists`](https://api.openalex.org/source-lists).

Each list is also a [source list](/data/source-lists/) entity (`api.openalex.org/source-lists/doyens`) carrying its maintainer, URL and loaded edition. Lists are matched to sources by ISSN, and only a list's current members count: a journal its maintainer has withdrawn is not `listed_in`. Each list is loaded from the maintainer's published file, so membership is as current as the loaded edition. Spotted a newer edition, or know an open, ISSN-keyed list we should add? [Tell us](/how-to/support/).

On [openalex.org](https://openalex.org), the same thing is the **listed in** filter on sources ([example](https://openalex.org/sources?filter=listed_in:doyens)) and **source listed in** on works ([example](https://openalex.org/works?filter=primary_location.source.listed_in:doyens)); group by it to see how a result set splits across lists.

A source list is not an [index](/data/indexes/). An index records which external registries list a given *work* ([`indexed_in`](/data/works/attributes/#indexed_in), e.g. `indexed_in:pubmed`); `listed_in` records which lists a *journal* is on. DOAJ has a journal list and an article index, and OpenAlex has an attribute for each: [`is_in_doaj`](/data/sources/attributes/#is_in_doaj) on the journal and [`indexed_in:doaj`](/data/works/attributes/#indexed_in) on the work. A work in a DOAJ journal lacks `indexed_in:doaj` when DOAJ's article index holds no record of that article; see [DOAJ: journal list and article index](/data/source-lists/#doaj-journal-list-and-article-index).

More lists will be added over time; the goal is a "quality vs. quantity" slider that users can adjust to their needs. Because the database is open, a list of sources to *exclude* is easy for one librarian to build and share; ask your local librarian if they've curated one.

### CWTS Core vs. Web of Science

The [Centre for Science and Technology Studies](https://www.cwts.nl/) (CWTS) at Leiden University maintains the **Core sources** list — the subset of OpenAlex sources included in their [Leiden Ranking Open Edition](https://open.leidenranking.com/). Filtering works by `primary_location.source.is_core:true` returns only publications from those sources, letting you explore the data behind the rankings (or negate it to see what they exclude). CWTS Core is **not** the [Web of Science Core Collection](https://webofscience.help.clarivate.com/Content/wos-core-collection/wos-core-collection.htm), Clarivate's selective journal list — the similar names are coincidence, and the two have different maintainers, criteria, and contents.

### Fully-OA journals and open access

Whether a journal is **fully open access** matters beyond the journal itself: it determines the [OA status](/data/works/open-access/) of the works inside it. An OA article in a fully-OA journal is **gold**; the same article in a toll-access journal is **hybrid** or **bronze** — so a work's `oa_status` links back to the source's openness recorded here. Two source fields carry the determination:

- [`is_in_doaj`](/data/sources/attributes/#is_in_doaj) — the journal is on [DOAJ](https://doaj.org/)'s journal list (about 23,700 sources). DOAJ verifies credibility and legitimacy; OpenAlex does no independent vetting, so use this field when legitimacy matters. If a journal is in DOAJ it is fully OA (`is_oa=true`, `is_in_doaj=true`).
- [`is_oa`](/data/sources/attributes/#is_oa) — the journal is fully OA, whether or not DOAJ lists it (about 78,000 sources).

Not every fully-OA journal is in DOAJ — smaller titles and journals from the developing world often aren't. A journal outside DOAJ gets `is_oa=true`, `is_in_doaj=false` when it is in [SciELO](https://scielo.org/), is free on [J-STAGE](https://www.jstage.jst.go.jp/) for its whole publishing span, or is flagged [`is_high_oa_rate`](/data/sources/attributes/#is_high_oa_rate). That flag comes from lists, not from checking articles: journals of publishers that publish only OA (MDPI, Academic Journals, Edorium Journals), SciELO journals, journals that run [Open Journal Systems](https://pkp.sfu.ca/software/ojs/) (treated as OA by default; they are about 37,000 of the 54,000 fully-OA journals outside DOAJ), and a fixed list of high-OA journals carried over from an older pipeline. OpenAlex doesn't look at whether every article is OA. **Flipped journals** carry an [`oa_flip_year`](/data/sources/attributes/#oa_flip_year): the year before the journal's first OA year, taken from that list or from the year it joined DOAJ. An OA article published *before* a journal's flip is hybrid or bronze, one published *after* is gold.

### APC data

The [article processing charge](https://en.wikipedia.org/wiki/Article_processing_charge) (APC) is the fee some journals charge to publish a work OA. At the source level OpenAlex records the journal's current **list price** in [`apc_prices`](/data/sources/attributes/#apc_prices) (per currency) and [`apc_usd`](/data/sources/attributes/#apc_usd), and, for about 12,400 journals, its list price for each year in [`apc_usd_by_year`](/data/sources/attributes/#apc_usd_by_year); at the [work](/data/works/attributes/#apc_list) level it records both the list price and OpenAlex's best estimate of what was actually paid. The year-by-year prices come from the [ScholCommLab APC dataset](https://doi.org/10.7910/DVN/AZ985C) (Matthias et al., 2026, version 2, CC0), which researchers compile from the public price lists of 14 large publishers (among them Elsevier, Springer Nature, Wiley, SAGE, Oxford and Cambridge University Presses, MDPI, Frontiers and IEEE) for 2019–2025, hybrid journals included; only years with an observed price are listed, and gaps are not filled. Other journals' list prices come from DOAJ plus manual curation, one current price each. A work's [`apc_list`](/data/works/attributes/#apc_list) uses the journal's price for the work's publication year when there is one, and today's price otherwise, so estimates for older works from journals outside the dataset (or from before 2019) still apply today's price to an older year. A fully-OA journal with no list price on record makes its works [`diamond`](/data/works/open-access/#oa-statuses) ("no fee on record"), so a journal whose fee we lack reads `diamond`, not `gold`, until its fee is recorded. DOAJ coverage skews toward fully-OA journals, so hybrid journals outside the dataset are thinly covered. For a worked example of estimating an institution's APC spend, see [Analyzing your institution](/how-to/analyzing-your-institution/#how-much-has-it-spent-on-apc-fees).

## Attributes

The full dictionary of every attribute on a source object lives on its own page: [Attributes](/data/sources/attributes/).

## In the API

The Sources endpoint is at [`api.openalex.org/sources`](https://api.openalex.org/sources). Fetch a single source by ID — [`/sources/S137773608`](https://api.openalex.org/sources/S137773608) — or a list, and [filter](/api/filtering/), search, sort, and group over the source [attributes](/data/sources/attributes/) (for example `filter=is_in_doaj:true,type:journal` or `group_by=type`). For the full list of endpoints see the [endpoints index](/api/endpoints/).
