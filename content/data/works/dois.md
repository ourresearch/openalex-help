---
title: "DOIs"
updated: 2026-12-15
description: "How DOIs appear on OpenAlex works: most have one, some carry several (a preprint and its article, a Zenodo concept and its versions); which one becomes the work's doi, how to find a work by any of them, and why a DOI prefix doesn't tell you the publisher."
tags: ["reference"]
synonyms: ["two DOIs", "multiple DOIs", "secondary DOI", "preprint DOI", "arXiv DOI", "concept DOI", "version DOI", "Zenodo DOI", "wrong DOI", "DOI prefix", "doi_starts_with", "publisher DOI prefix", "all works from a publisher", "SSRN DOI", "10.2139", "10.1016"]
---
Most works have a single DOI, but some have several. A paper posted to arXiv gets an arXiv DOI (`10.48550/arxiv.1102.1523`), then a new one when a journal publishes it (`10.1109/mcse.2011.37`). Both point to the same work, *The NumPy Array* ([W2146292423](https://api.openalex.org/works/W2146292423?select=id,doi,locations)). Other reasons include a working paper and its journal version, a Zenodo record's version DOIs, and a dataset registered in two places.

OpenAlex keeps every DOI by giving each [location](/data/locations/) (each copy of the work) its own [`doi`](/data/locations/#doi): the NumPy work's arXiv location carries the arXiv DOI and its journal location carries the journal DOI. The [`doi` filter](/data/works/attributes/#doi) matches all of a work's DOIs, so either one finds it. The work's own [`doi`](/data/works/attributes/#doi) holds the best one, picked as described [below](#which-doi-is-the-works-doi).

## Examples

| Situation | Example | DOIs |
|---|---|---|
| Preprint and journal article | *The NumPy Array* ([W2146292423](https://api.openalex.org/works/W2146292423)) | `10.48550/arxiv.1102.1523` (arXiv), `10.1109/mcse.2011.37` (journal) |
| Working paper and journal article | *The Worldwide Governance Indicators* ([W2127999605](https://api.openalex.org/works/W2127999605)) | `10.1596/1813-9450-5430` (World Bank), `10.1017/s1876404511200046` (*Hague Journal on the Rule of Law*) |
| Zenodo concept and version | *Suggestions for Calculating Nest Success* ([W55139997](https://api.openalex.org/works/W55139997)) | `10.5281/zenodo.16204874` (concept), `10.5281/zenodo.16204875` (version) |
| One dataset, two registries | *OntoNotes Release 5.0* ([W3139377003](https://api.openalex.org/works/W3139377003)) | `10.35111/xmhb-2b84` (LDC), `10.5683/sp2/kpkfpi` (Borealis) |

## Which DOI is the work's `doi`

The work's `doi` is picked by source:

1. A Crossref DOI, with a published version's DOI ahead of a preprint's.
2. A DataCite DOI, with a concept DOI ahead of its version DOIs. (arXiv and Zenodo DOIs are DataCite DOIs.)
3. A DOI printed on a PubMed, MAG, or repository record.
4. A DOI registered with one of the smaller registration agencies OpenAlex reads: mEDRA, the EU Publications Office, KISTI or Airiti.

One exception to that order: when a work's only Crossref DOI is a preprint's (SSRN, Research Square, bioRxiv and the like) and the journal's own published copy on the work has a DOI registered with DataCite, mEDRA, KISTI, the EU Publications Office or Airiti, the journal's DOI is the work's `doi`. An article in *Phainomena* and its SSRN preprint are one such work ([W7154657832](https://api.openalex.org/works/W7154657832?select=id,doi,locations) serves `10.32022/phi35.2026.136-137.8`, not `10.2139/ssrn.7311158`).

When two Crossref DOIs tie, for instance two deposits of one published version, the more recently registered one wins: a publisher's older deposit of the same item is often a dead DOI. One exception: when a journal article leads the work and a book edition of it is on the same work, the journal article's DOI wins whichever was registered later. A *Foundations and Trends* issue and its book reissue are one such work ([W4386462962](https://api.openalex.org/works/W4386462962?select=id,doi,locations) serves `10.1561/0200000104`, not the book's `10.1561/9781638282259`). Any other tie goes to the alphabetically first DOI. The other DOIs are not lost: each stays on its location.

## Finding a work by any of its DOIs

- The works [`doi` filter](/data/works/attributes/#doi) matches the work's own `doi` **or** any location's `doi`, so a preprint DOI finds the published work: [`/works?filter=doi:10.48550/arxiv.1102.1523`](https://api.openalex.org/works?filter=doi:10.48550/arxiv.1102.1523) returns W2146292423.
- A single lookup works the same way: [`/works/doi:10.48550/arxiv.1102.1523`](https://api.openalex.org/works/doi:10.48550/arxiv.1102.1523).
- To list every DOI of a work, read its locations: [`/works/W2146292423?select=id,doi,locations`](https://api.openalex.org/works/W2146292423?select=id,doi,locations).
- `has_doi` checks only the work's own `doi`.

Matching a list of DOIs (up to 100 OR-ed with `|`) can return fewer works than you sent DOIs. That happens when two of your DOIs belong to the same work: a preprint DOI and its article DOI both find one work.

## DOI prefixes don't tell you the publisher

It's tempting to use a DOI's prefix (the part before the slash, like `10.1016` for Elsevier or `10.2139` for SSRN) to find everything from one publisher, journal or repository. It gives wrong answers in both directions, so use the source and publisher filters below instead. (A prefix can't pick out one journal at all: Elsevier's thousands of journals share `10.1016`.)

- **A prefix filter misses works.** [`doi_starts_with`](/api/filtering/#works-filter-keys) checks only the work's own `doi`. When OpenAlex matches an SSRN paper to its later journal version, it merges the two into one work whose `doi` is the journal's, and the SSRN DOI stays on the SSRN location. So [`doi_starts_with:10.2139/`](https://api.openalex.org/works?filter=doi_starts_with:10.2139/) finds about 785,000 works, while [`locations.source.id:S4210172589`](https://api.openalex.org/works?filter=locations.source.id:S4210172589), every work with an SSRN location, finds about 1.8 million (December 2026). For example, [this 2006 accounting article](https://api.openalex.org/works/doi:10.2139/ssrn.869924?select=id,doi,locations) has a Taylor & Francis `doi`, and its SSRN location keeps `10.2139/ssrn.869924`.
- **Journals keep their DOIs when they change publishers.** Crossref moves a journal's existing DOIs to its new publisher [without changing them](https://www.crossref.org/documentation/register-maintain-records/creating-and-managing-dois/transferring-responsibility-for-dois/). *International Journal of Surgery* moved from Elsevier to Wolters Kluwer, and [about 12,000 of its 18,000 articles](https://api.openalex.org/works?filter=primary_location.source.id:S67965910,doi_starts_with:10.1016/) still start with Elsevier's `10.1016`. A publisher also collects prefixes from the imprints and journals it buys: some Elsevier articles carry Academic Press's `10.1006`. In all, about a million `10.1016` works belong to other publishers, and about 1.6 million Elsevier works have DOIs with other prefixes.

| To find | Use |
|---|---|
| A publisher's works, including its imprints (by each journal's current publisher in OpenAlex, not who published it at the time) | [`primary_location.source.publisher_lineage:P4310320990`](https://api.openalex.org/works?filter=primary_location.source.publisher_lineage:P4310320990) (Elsevier) |
| A journal's works | `primary_location.source.id:` and the journal's [source](/data/sources/) ID |
| Works with a copy in a repository or on a preprint server, published elsewhere or not | [`locations.source.id:S4210172589`](https://api.openalex.org/works?filter=locations.source.id:S4210172589) (SSRN) |
| Works whose primary location is SSRN (usually ones not matched to a journal version) | [`primary_location.source.id:S4210172589`](https://api.openalex.org/works?filter=primary_location.source.id:S4210172589) |
| Specific works by DOI | `doi:`, which matches any of a work's DOIs |

`locations` checks every copy of a work, while `primary_location` checks only its main copy. Find the IDs with [`/publishers?search=elsevier`](https://api.openalex.org/publishers?search=elsevier) (take the parent publisher, not an imprint) or [`/sources?search=ssrn`](https://api.openalex.org/sources?search=ssrn). To reach the SSRN copy inside a merged work, read its `locations` and take the one whose `source.id` is SSRN's: it carries the `10.2139` DOI and usually `version: submittedVersion`. Keep `doi_starts_with` for questions about the DOI strings themselves, and end the prefix with a slash (`10.1016/`) so it can't match a longer prefix.

## When a DOI belongs somewhere else

Occasionally a work holds a DOI for something that isn't a version of it, such as a book review merged into the book it reviews. That is a matching error. Report the work and the DOI that doesn't belong; see [Fixing data errors](/how-to/fixing-data-errors/).
