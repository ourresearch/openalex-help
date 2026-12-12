---
title: "Open access"
updated: 2026-12-12
description: "How OpenAlex determines whether a work is Open Access — the status taxonomy (diamond, gold, green, hybrid, bronze), OA locations, best-location selection, and licenses."
tags: ["reference"]
source_id: "24347035046295"
source_url: "https://help.openalex.org/hc/en-us/articles/24347035046295-Open-Access-OA"
source_updated: "2024-07-30"
---
There are [many ways to define Open Access](https://peerj.com/articles/4375/#literature-review). OpenAlex uses a broad one: a work is OA if there's a URL where you can read its full text without paying money or logging in. Of the roughly 300 million works in OpenAlex's default view, about [118 million (39%) are Open Access](https://openalex.org/works?filter=open_access.is_oa%3Atrue) by this definition.

For each work, OpenAlex decides whether it meets the definition using several techniques — checking whether its journal is on the journal list of the [Directory of Open Access Journals](https://doaj.org/) (DOAJ; this is the journal-level [`is_in_doaj`](/data/sources/attributes/#is_in_doaj), not the article-level `indexed_in:doaj`: see [DOAJ: journal list and article index](/data/source-lists/#doaj-journal-list-and-article-index)), looking for a free copy on the publisher's page, and searching repositories for deposited versions. When a work is OA, OpenAlex gives you a link to its full text.

On the [Work object](/data/works/), this information lives in the `open_access` object:

| Field | What it tells you |
|---|---|
| `is_oa` | Whether any free, legal full-text copy exists |
| `oa_status` | Which kind of OA (see the status taxonomy below) |
| `oa_url` | The best full-text link OpenAlex found |
| `any_repository_has_fulltext` | Whether at least one repository holds a full-text copy |

## OA statuses

Beyond the yes/no of `is_oa`, OpenAlex assigns every work an **OA status** — the "colors" widely used in OA research and policy:

| Status | Meaning | Works |
|---|---|---|
| [`diamond`](https://en.wikipedia.org/wiki/Diamond_open_access) | Published in a fully-OA journal with no article processing charge (APC) on record: either the journal is known to charge none, or OpenAlex has no fee for it yet (see below) | ~22M (7%) |
| `gold` | Published in a fully-OA journal that has an APC on record; also, for now, an open publisher record with no journal (see below) | ~14M (5%) |
| `green` | Toll-access on the publisher landing page, but a free copy exists in an [OA repository](https://en.wikipedia.org/wiki/Open-access_repository) | ~57M (19%) |
| `hybrid` | Free under an open license in a toll-access journal | ~10M (3%) |
| `bronze` | Free to read on the publisher landing page, but without an identifiable open license | ~15M (5%) |
| `closed` | Everything else | ~182M (61%) |

Counts are for the default view (the core corpus, without components or pulled works), December 2026; the [live counts](https://api.openalex.org/works?group_by=open_access.oa_status) move daily.

Four things follow from these definitions that often surprise people:

- **Status depends on the journal, not just the article.** The same freely readable article is `gold` (or `diamond`) in a fully-OA journal but `hybrid` or `bronze` in a toll-access one. How OpenAlex determines whether a journal is fully OA — including journals that "flipped" to OA partway through their run — is covered in [Journal quality & OA status](/data/sources/#about).
- **Diamond means "no fee on record", not a confirmed free journal.** OpenAlex calls a work `diamond` when its journal is fully OA and the journal's [APC list price](/data/sources/#apc-data) is zero or missing. Many fully-OA journals' fees aren't on record yet, so some `diamond` works sit in journals that do charge authors. When we record a journal's fee, its works become `gold`. If a journal that charges an APC shows as `diamond`, [file a ticket](https://openalex.org/contact) with a link to the journal's fee page.
- **An open publisher record with no journal is `gold`, for now.** When a work's best open copy is a Crossref record that OpenAlex hasn't tied to a journal (its location has no `source`), the work is labelled `gold`: many such records are peer reviews, comments or supplements of fully-OA journals (Copernicus, eLife, F1000) that aren't bound to their journal yet. About [1.2 million gold works (9%)](https://api.openalex.org/works?filter=open_access.oa_status:gold,best_oa_location.source.id:null) are labelled this way, such as NIST's report *The NIST definition of cloud computing* ([W2275530856](https://api.openalex.org/works/W2275530856?select=id,display_name,open_access,best_oa_location)). A preprint server's record, or a repository or DataCite record, with no journal is `green` instead.
- **The hybrid/bronze line is drawn by license.** A free-to-read article in a toll-access journal is `hybrid` if it carries an open license and `bronze` if it doesn't. What counts as an open license is defined below.

You can filter and group works by status — for example, [group all works by `oa_status`](https://api.openalex.org/works?group_by=open_access.oa_status) — so the taxonomy is countable, not just descriptive.

## OA locations

A work's OA evidence lives in its [locations](/data/locations/) — the individual places (journal pages, repositories) where copies of the work are hosted. Each location records whether that copy is OA (`is_oa`), plus its `landing_page_url`, `pdf_url`, `license`, [`version`](/data/locations/), and host `source`.

**What counts as an OA location?** OpenAlex is flexible: in general, if a page makes the full text of an article available for free — directly on the page, through a PDF link, or in an embedded reader — it counts. There are two deliberate exceptions, both about keeping links usable and machine-readable:

- **Sites requiring registration.** [ResearchGate](https://www.researchgate.net/), a well-known academic social network, requires login before reading. OpenAlex already excludes it to stay on the right side of publishing agreements, but the registration wall would be a deal-breaker on its own.
- **Sites gated by [CAPTCHAs](https://en.wikipedia.org/wiki/CAPTCHA).** These make it hard for automated systems to verify that full text is really there, and make the links less useful — you never know whether a request will return the article or a puzzle.

[SSRN](https://www.ssrn.com/index.cfm/en/) is not an exception, although it asks for an account after a few downloads: its copies count as open, and SSRN is the [best open copy of about 1.3 million works](https://api.openalex.org/works?filter=best_oa_location.source.id:S4210172589).

**Publisher-hosted vs. repository-hosted.** Locations broadly split into two kinds, visible via the location's `source.type`. A **publisher-hosted** location is provided by the work's original publisher through its canonical URL, as a published or accepted version. A **repository** location is a copy in an OA repository — most commonly an institutional repository run by a university library, or a subject repository like [PubMed Central](https://pmc.ncbi.nlm.nih.gov/) or [arXiv](https://arxiv.org/). One edge case: **preprint servers count as repositories**, even when the preprint is the only, final version of the document — a work whose DOI points to Research Square or bioRxiv still has a repository-hosted location, not a publisher-hosted one.

## The best OA location

When a work has more than one OA location, OpenAlex designates one as `best_oa_location`. It sorts all of the work's locations and takes the first open one. The sort, in order:

1. **Crossref records first.** A copy registered at Crossref under a DOI comes before every other copy: the publisher's published version first, then any other Crossref DOI, including a preprint server's (bioRxiv, SSRN, Research Square). A preprint server's DOI drops to the end instead when the work also holds the published version at its publisher from another source, such as the journal's own site.
2. **[Version](/data/locations/#version) and PDF link**, for every other copy: `publishedVersion` with a `pdf_url`, then `publishedVersion` without one, then `acceptedVersion` with and without, then `submittedVersion` with and without, then copies that state no version.
3. **Repository rankings**, on a tie: a copy at Europe PMC first, then PubMed Central, then arXiv, then a site on a `.edu` domain, then the rest.
4. **Host kind**, if still tied: publisher-hosted beats repository-hosted.

Two adjustments follow the sort:

- If the first open copy has no PDF link, an open copy that has one is chosen instead, when it matches the first on host kind, version, OA status and license and isn't another Crossref record.
- If the first open copy is a preprint server's Crossref DOI and the work also holds its publisher's (closed) version of record, an open accepted or published copy in a repository is chosen instead, when it has a PDF link or is PubMed Central's full text and has the same OA status.

A copy on a host that no longer serves it, or a late re-post of an old paper, sorts after every other copy. For example, [W2584466409](https://api.openalex.org/works/W2584466409?select=id,best_oa_location,locations) has the same open published PDF at its journal and in PubMed Central. PubMed Central is the best open copy: the journal's DOI is registered with mEDRA, not Crossref, so the two tie on version and PDF link, and the repository ranking decides before host kind.

The `oa_url` on the work's `open_access` object is the URL of this best location.

## Licenses

There are many definitions of what constitutes an OA license — [BOAI](https://www.budapestopenaccessinitiative.org/read), [SPARC](https://sparcopen.org/open-access/), and others (see [this literature review](https://peerj.com/articles/4375/#literature-review) for a fuller list). OpenAlex's job is not to decide which definition is "truly" open, but to collect the data users need to make their own decisions: each location carries the `license` OpenAlex found for that copy, or null if none was found.

For the purposes it does need a definition for — chiefly drawing the hybrid/bronze line — OpenAlex errs toward **inclusiveness**: the cutoff for "is this license open" is deliberately low, and even relatively restrictive licenses like [CC-BY-NC-ND](https://creativecommons.org/licenses/by-nc-nd/2.0/) count. Downstream users who need a stricter standard (for example, funders that mandate CC-BY) can filter on the license values themselves.

Licenses OpenAlex counts as open include:

- Any [Creative Commons](https://creativecommons.org/licenses/) license
- Public domain / [CC0](https://creativecommons.org/share-your-work/public-domain/cc0/)
- Publisher-specific open licenses such as [ACS Editors' Choice](https://pubs.acs.org/page/policy/authorchoice_termsofuse.html) and the [APS accepted-manuscript license](http://link.aps.org/licenses/aps-default-accepted-manuscript-license#accepted)
- Many less-common licenses, as long as they grant users sufficient rights to freely use and redistribute content

Licenses OpenAlex recognizes but does **not** count as open include the [Elsevier user license](https://www.elsevier.com/about/policies/open-access-licenses/elsevier-user-license), which doesn't allow redistribution. Expect these lists to grow and change.

One pseudo-license to know about: **`other-oa`** marks copies that are open but carry no specific license OpenAlex can name: for example, a repository record that says only `info:eu-repo/semantics/openAccess`.

## OA dates

The [Unpaywall API format](/access/unpaywall/) (see [its data-format reference](https://unpaywall.org/data-format#oa-location-object)) gives each open copy an `oa_date`. It was meant to say when the copy first became available at that location. Today it doesn't: on every open copy it is simply the work's publication date, whether the copy is the publisher's or a repository's.

So `oa_date` can't tell you when a paper was deposited in a repository, or when a delayed or bronze copy opened. Don't use it to check embargoes or deposit compliance (for example REF or funder mandates); check the repository's own record for the deposit date. And because every copy carries the same date, `first_oa_location` (defined as the copy with the earliest `oa_date`) is always the same as `best_oa_location`.

## Article processing charges

The **article processing charge** (APC) is the fee some journals charge authors to make a work OA — relevant to `gold` and `hybrid` works. OpenAlex estimates APCs at both the work level (`apc_list`, `apc_paid`) and the source level. Where that data comes from, its limitations, and how to estimate an institution's APC spend are covered in [Journal quality & OA status](/data/sources/#about).

## Related pages

- [Journal quality & OA status](/data/sources/#about) — how fully-OA journals are identified, flipped journals, and APC data
- [Versions](/data/locations/) — submitted, accepted, and published versions and how they interact with OA
- [Sources](/data/sources/) — how works connect to journals and repositories through locations
- [Works API reference](/data/works/) — the `open_access` and location objects
- [Why is this publication labeled as 'closed' when it is clearly Open Access?](/how-to/fixing-data-errors/#how-do-i-fix-a-works-open-access-status)
