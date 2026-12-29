---
title: "Overview"
updated: 2026-12-16
description: "Consistent, controlled handles on things that already exist crisply in the real world — work types, countries, licenses, and more."
tags: ["reference"]
---
**Vocabulary** entities are a convenient, consistent vocabulary around things that already have very clear real-world existence, with no fuzziness for OpenAlex to adjudicate. We don't decide what a [country](/data/countries/) *is*, or invent the concept of a CC-BY [license](/data/licenses/) — we just attach a consistent handle to each one so you can filter and group by it reliably.

This is the key contrast with [native entities](/data/native/): a native ID like an [author](/data/authors/) ID represents a judgment call that could be wrong and can be [corrected](/data/curations/). A vocabulary value like `article` or `US` represents no judgment call — the boundary is already crisp; we've only standardized the label. So vocabulary pages have a **Values** section (the full controlled list) rather than a curation story.

Vocabulary entities generally use short, human-readable IDs (`en` for English, `US` for the United States, `article` for a journal article) rather than the minted `W`/`A`/`S` scheme.

## The vocabulary entities

- [**Work types**](/data/work-types/) — article, preprint, dataset, book, and the rest of a work's `type`.
- [**Contributor roles**](/data/contributor-roles/): the 14 CRediT roles a person can play on a work (conceptualization, software, writing – original draft, and the rest), editor and translator, as stated for each person.
- [**Author types**](/data/author-types/): human, organization or software agent, the kind of author named on a byline, where stated.
- [**Source types**](/data/source-types/) — journal, conference, repository, ebook platform, and other venue kinds.
- [**Institution types**](/data/institution-types/) — education, healthcare, company, government, and so on.
- [**Trial statuses**](/data/trial-statuses/) and [**intervention types**](/data/intervention-types/): where a [clinical trial](/data/clinical-trials/) stands, and the kinds of thing it tests, as the registry states them. A trial's phase is a number, 0 to 4, so it has no vocabulary of its own.
- [**Countries**](/data/countries/) and [**continents**](/data/continents/) — geography: countries as ISO codes, continents as Wikidata IDs (`Q15` for Africa).
- [**Languages**](/data/languages/) — the language of a work's metadata, as ISO 639-1 codes.
- [**Licenses**](/data/licenses/) — the Creative Commons and other licenses a location can carry.
- [**Indexes**](/data/indexes/) — the external registries (Crossref, PubMed, DOAJ, …) a work's record can come from. These are vocabulary, not native: we're not minting judgment-call IDs, just consistent handles on crisply-existing lists.
- [**Source lists**](/data/source-lists/) — the external journal lists (DOAJ, CWTS Core, national lists) a source can appear on. Membership only; OpenAlex endorses none of them. DOAJ has a journal list and an article index, and OpenAlex has an attribute for each: [`is_in_doaj`](/data/sources/attributes/#is_in_doaj) on the journal and [`indexed_in:doaj`](/data/works/attributes/#indexed_in) on the work. A work in a DOAJ journal lacks `indexed_in:doaj` when DOAJ's article index holds no record of that article; see [DOAJ: journal list and article index](/data/source-lists/#doaj-journal-list-and-article-index).

Some classification systems that *look* like vocabularies — [topics, fields, subfields, domains](/data/aboutness/) — are grouped under [Aboutness](/data/aboutness/) instead, because assigning them to a work involves real inference. [Study designs](/data/study-designs/) sit there too for the same reason: the seven values come from PubMed's vocabulary, but every work gets them from automated tagging.
