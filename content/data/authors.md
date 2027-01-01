---
title: "Overview"
updated: 2027-01-01
description: "What an author is, why a profile is built from its works, and what every attribute on an author object means."
tags: ["reference"]
source_id: "24347048891543"
source_url: "https://help.openalex.org/hc/en-us/articles/24347048891543-Author-disambiguation"
source_updated: "2026-03-06"
entity:
  example: "A5023888391"
  api: "authors"
  linksTo:
    - "authorships"
    - "institutions"
---
An **author** is a person who creates [works](/data/works/) — a researcher, scholar, or anyone credited on a scholarly document. Authors are one of OpenAlex's [native entities](/data/native/): OpenAlex mints each a stable ID by *disambiguating* the messy author-name strings that appear on works into real-world people. There are about 100 million disambiguated authors with works ([count](https://api.openalex.org/authors?per_page=1)). Some bylines also name an organization or a software agent, such as an AI system, as an author; [`type`](#type) says which kind of author a profile is, where stated. An author's OpenAlex ID looks like `A5023888391`; fetch one at [`api.openalex.org/authors/A5023888391`](https://api.openalex.org/authors/A5023888391).

This page covers what a profile is and what every attribute means. How profiles are built from raw author names is on [Disambiguation](/data/authors/disambiguation/); how OpenAlex sources and uses ORCID iDs — and why a profile may be missing one — is on [ORCID](/data/authors/orcid/).

## About

Scholarly works list author names in all sorts of ways. "J. Smith," "John Smith," and "John A. Smith" might all be the same person — or three different people. OpenAlex builds author profiles by **disambiguating** those names — deciding which authorships across millions of works belong to the same real-world person, and giving each person a stable ID. How that works — which system matched which works, how the nightly matcher decides, how accurate profiles are, and the ways it fails — is on [Disambiguation](/data/authors/disambiguation/). How ORCID fits in is on [ORCID](/data/authors/orcid/).

### A profile is built from its works

This is the single most useful thing to understand about author profiles: **a profile is a set of works, and almost everything else on it is computed from those works.** The alternate names are the name variants printed on the linked works. The affiliations are the institutions those works carry. The topics, the citation counts, `works_count`, `summary_stats` — all derived. OpenAlex doesn't store them separately, and nobody can edit them directly. One thing never comes from the works: the [current institution](#current_institutions), which the author or their institution sets.

So the fix for nearly any author problem is to change *which works belong to the profile*, and let everything else follow:

- **A wrong institution on a profile** is there because some linked work carries it. Ask which work, and either remove that work (if it isn't the author's) or correct its affiliation (if it is — that's an [affiliation fix](/access/fixing-errors/affiliations/), not an author fix).
- **Removing a name variant** detaches every work printed under that name — and with them, any institution, topic, or citation those works were contributing. Institutions still supported by the works you keep stay put.
- **Removing a work** likewise takes its affiliations with it, for the same reason.
- **"Merging" duplicate profiles** is just moving the works from one to the other. There's no separate merge operation underneath. The emptied profile is deleted the same day unless someone has claimed it: its ID then returns 404 and doesn't redirect to the profile that took the works.

If you're ever surprised that an institution, name, or topic disappeared from a profile after an edit, this is why: you changed the works, and the profile re-derived itself. See [Fixing errors: Authors](/access/fixing-errors/authors/) for the mechanics, and [Disambiguation § Known failure modes](/data/authors/disambiguation/#known-failure-modes) for the two classic ways profiles go wrong.

## Attributes

This is the canonical dictionary of every attribute on an **author** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`ids`](/data/common-attributes/#ids), [`display_name`](/data/common-attributes/#display_name), [`works_count`](/data/common-attributes/#works_count), [`cited_by_count`](/data/common-attributes/#cited_by_count), [`summary_stats`](/data/common-attributes/#summary_stats), [`counts_by_year`](/data/common-attributes/#counts_by_year), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/); author-specific notes on them are below.

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this author, e.g. `https://openalex.org/A5023888391`. See [Common attributes](/data/common-attributes/#id).

### `ids`
*Object.* All known external identifiers for this author, as URIs where possible; a key with no value is present as `null`. Author keys are `openalex`, `orcid` and `observed_orcids`, plus `ror` on an [organization](/data/author-types/#how-organizations-are-found) author whose source gives its [ROR](https://ror.org/) ID (the key is left out on every other author). Filter, group_by and sort with [`orcid`](#orcid), which matches the primary or any observed ORCID; `observed_orcids` is not a filter. Filter with `ids.ror` (or `ror`), e.g. [`/authors?filter=ror:0566bfb96`](https://api.openalex.org/authors?filter=ror:0566bfb96), or look one up with [`/authors/ror:0566bfb96`](https://api.openalex.org/authors/ror:0566bfb96), which returns the profile with the most works.

### `display_name`
*String.* The author's name — the single most-frequent, most-informative form observed across their works. See [Common attributes](/data/common-attributes/#display_name). Filterable and sortable; free-text name search uses the `search` parameter (the `display_name.search` filter is deprecated).

### `type`
*String.* What kind of author this is: `human`, `organization` or `software-agent`, or null when not stated. Most profiles are null, and null does not mean human. A profile takes a type only when every authorship on it has that same type. See [Author types](/data/author-types/) for what each means and how software agents and organizations are found. Filter and group_by with `type`, e.g. [`/authors?filter=type:software-agent`](https://api.openalex.org/authors?filter=type:software-agent).

### `is_claimed`
*Boolean.* `true` when the person this profile describes has [claimed it](/access/fixing-errors/authors/#claim-your-profile): they signed in to OpenAlex and were verified as its owner, so they can fix it themselves. It is only a yes or no: nothing public says who claimed the profile, when, or from which account. It updates once a day, so a claim approved today shows by tomorrow. Filter and group_by with `is_claimed`, e.g. [`/authors?filter=is_claimed:true`](https://api.openalex.org/authors?filter=is_claimed:true). To see which researchers at an institution haven't claimed their profiles yet: [`/authors?filter=last_known_institutions.lineage:I136199984,is_claimed:false`](https://api.openalex.org/authors?filter=last_known_institutions.lineage:I136199984,is_claimed:false).

### `display_name_alternatives`
*List.* Other name strings seen for this author, deduplicated (e.g. `["Jason Priem", "Priem, Jason"]`). Useful for matching against name forms that differ from the canonical [`display_name`](#display_name).

### `orcid`
*String.* The author's primary [ORCID](https://orcid.org/) iD as a URL, or null. Set by the profile's owner if they have [curated it](/how-to/fixing-authors/#how-do-i-set-or-correct-my-orcid), otherwise the trusted ORCID on the most of the profile's works, and when no work carries a trusted ORCID, the ORCID the profile was created with ([how the primary is chosen](/data/authors/orcid/#how-the-primary-orcid-is-chosen)). Null is the common case: only about one profile in ten has one. Filter with `orcid:` (matches the primary or any observed ORCID) and `has_orcid:true`/`false`. Everything else, including why a profile can have several and why one can be wrong: [ORCID](/data/authors/orcid/).

### `observed_orcids`
*List.* Every ORCID iD trusted on this author's works, as URLs, with the primary [`orcid`](#orcid) always first. Not editable directly: like [`display_name_alternatives`](#display_name_alternatives), it is computed from the works on the profile, so change the works (or the primary) and the list follows. It is not a filter: use `orcid:`, which matches every ORCID in this list. A long list on one profile usually means the profile is overmerged; see [ORCID § Why a profile can have more than one ORCID](/data/authors/orcid/#why-a-profile-can-have-more-than-one-orcid).

### `full_name`
*String.* The author's full name as parsed from their works. In practice usually identical to [`display_name`](#display_name).

### `raw_author_names`
*List.* The exact raw author-name strings, as they appeared on the source works, that were clustered into this author during [disambiguation](#about). The unnormalized inputs behind [`display_name_alternatives`](#display_name_alternatives). Names on a profile leave out a person's dates of birth and death and their student, staff or national ID number, which some library catalogues and repositories print beside the name.

### `affiliations`
*List.* The author's affiliation history: one entry per [institution](/data/institutions/), each `{ institution, years }`, where `institution` is a dehydrated institution (with `id`, `ror`, `display_name`, `country_code`, `type`, `lineage`) and `years` lists the publication years OpenAlex saw them there. Derived from the [`authorships`](/data/authorships/) on the author's works, every publication year included. To see the works behind an entry, query [works](/data/works/) filtered by `author.id` and the institution, and group by year. Filter/sort/group_by on the dotted sub-fields `affiliations.institution.id`, `.ror`, `.country_code`, `.type`, and `.lineage`.

### `current_institutions`
*List.* Where the author works now, as they or their institution told us. Each entry is a dehydrated [institution](/data/institutions/) (`id`, `ror`, `display_name`, `country_code`, `type`, `lineage`), the same format as [`last_known_institutions`](#last_known_institutions). There can be several, for someone with more than one job.

**Almost nobody has set it yet.** The field is new (31 December 2026), so expect an empty list (`[]`) on nearly every profile. It holds what someone with a claimed profile chose at sign-up or in [Settings](https://openalex.org/settings/profile), or what they or their institution set [through the API](/api/author-curation/#modify-current_institutions). OpenAlex never fills it in from papers, and an empty list doesn't mean the person has no job. A filter on it finds only the people who have set it: to find an institution's researchers, use `last_known_institutions.lineage`.

**How it differs from `last_known_institutions`:**

| | `current_institutions` | `last_known_institutions` |
|---|---|---|
| What it says | Where the author works now | The institutions on their most recent papers |
| Where it comes from | The author, or their institution | OpenAlex reads it from the papers |
| Who has it | Very few people so far | A little over half of all authors |
| When it changes | When someone changes it | When a newer paper names another institution |

For example, someone moves from the University of Toronto to Boston University. Their last known institution stays Toronto until a paper with their Boston address comes out, which can take a year or more. Their current institution says Boston University as soon as they set it.

```json
"current_institutions": [
  {
    "id": "https://openalex.org/I4200000001",
    "ror": "https://ror.org/02nr0ka47",
    "display_name": "OpenAlex",
    "country_code": "CA",
    "type": "nonprofit",
    "lineage": ["https://openalex.org/I4200000001"]
  }
]
```

Two kinds of people can set it: the author, on a profile they have [claimed](/access/fixing-errors/authors/#claim-your-profile), and a [member institution](/access/pricing/)'s curators, for their own people. The author's own edit always wins. See [how to set it](/how-to/fixing-authors/#how-do-i-set-my-current-institution).

Filter/sort/group_by on `current_institutions.id`, `.ror` and `.lineage`. `.lineage` also finds people at the institution's parts, such as its labs and hospitals: [`/authors?filter=current_institutions.lineage:I4200000001`](https://api.openalex.org/authors?filter=current_institutions.lineage:I4200000001). In OQL: `authors where current institution is (I4200000001)`, or `exact current institution` to leave out its parts.

### `last_known_institutions`
*List.* The [institution(s)](/data/institutions/) on the author's works from the most recent publication year in which any of their works names one, dehydrated (`id`, `ror`, `display_name`, `country_code`, `type`, `lineage`), or an empty list / null when none of their works names an institution. A newer work with no institution on it doesn't empty the list. The institution on the most of those works comes first; ties go to the one on more of the author's works overall. Being first doesn't mean it is their main or current institution. The list comes from their papers, so it isn't necessarily where they work now (that is [`current_institutions`](#current_institutions), when someone has set it); every institution, with years, is in [`affiliations`](#affiliations). Filter/sort/group_by on `last_known_institutions.id`, `.ror`, `.country_code`, `.continent`, `.is_global_south`, `.type`, and `.lineage`; filter by the institution's region or city with `last_known_institutions.geo.region` and `.geo.city` (looked up at query time).

### `topics`
*List.* The [topics](/data/topics/) this author works on most, ranked, each with a `count` of the author's works on it plus its `subfield`, `field`, and `domain`. Filter and group_by with `topics.id`, or by the hierarchy with `topics.subfield.id`, `topics.field.id`, and `topics.domain.id` (authors with that subfield, field or domain among their top topics), e.g. [`/authors?filter=topics.subfield.id:1702`](https://api.openalex.org/authors?filter=topics.subfield.id:1702) for authors working in Artificial Intelligence. In OQL: `authors where subfield is (subfields/1702)`. See [Aboutness](/data/aboutness/) for how topics are assigned.

### `topic_share`
*List.* The author's share of world output on each [topic](/data/topics/): a `value` measuring how concentrated the author is on that topic relative to everyone. Higher means the author accounts for a larger fraction of that topic's works. Filter and group_by with `topic_share.id`.

### `x_concepts` *(deprecated)*
*List.* Legacy [concept](/data/concepts/) tags the author works on: the five concepts on the most of the author's works, ordered by `score`. Each has the concept's `id` (e.g. `https://openalex.org/C41008148`), `wikidata`, `display_name`, `level` (0–5) and a `score` (0–1: the highest score the concept has on any of the author's works). Concepts are a superseded classification retained for continuity; [`topics`](#topics) are the current one. Filter and group_by with `x_concepts.id`, e.g. [`/authors?filter=x_concepts.id:C41008148`](https://api.openalex.org/authors?filter=x_concepts.id:C41008148).

### `works_count`
*Integer.* Number of [works](/data/works/) by this author. See [Common attributes](/data/common-attributes/#works_count). Filterable, sortable, and groupable. Authors with `works_count:0` (e.g. a claimed profile whose works were all moved away) are hidden from list results by default.

### `cited_by_count`
*Integer.* Total citations across all of this author's works. See [Common attributes](/data/common-attributes/#cited_by_count).

### `summary_stats`
*Object.* Precomputed bibliometric indicators — `2yr_mean_citedness`, `h_index`, `i10_index`. See [Common attributes](/data/common-attributes/#summary_stats). Each sub-field is filterable, sortable, and groupable (e.g. `summary_stats.h_index:>40`).

### `counts_by_year`
*List.* Per-year `{ year, works_count, oa_works_count, cited_by_count }`: works the author published that year, and citations their works received that year. See [Common attributes](/data/common-attributes/#counts_by_year) — including why the array's sort direction isn't consistent across entity types (sort by `year` yourself).

### `works_api_url`
*String.* A ready-made [Works API](/data/works/) URL that returns this author's works — `https://api.openalex.org/works?filter=author.id:A…`. A convenience so you don't have to build the filter yourself.

### `awards_count`
*Integer.* The number of [awards](/data/awards/) (grants) that list this author among their [`investigators`](/data/awards/#investigators): the awards [`awards_api_url`](#awards_api_url) returns.

### `awards_api_url`
*String.* A ready-made [Awards](/data/awards/) API URL for the awards that list this author as an investigator, e.g. `https://api.openalex.org/awards?filter=investigators.author.id:A5023888391`.

### `block_key`
*String.* An internal blocking key (a coarse name signature, e.g. `j priem`) used during [disambiguation](#about) to group candidate authorships before finer clustering. Exposed mainly for debugging; filterable/sortable/groupable.

### `created_date`
*String.* The date OpenAlex added the earliest of this author's works, not the date the profile was made (`YYYY-MM-DDTHH:MM:SS`; only the day is recorded, so the time is always `00:00:00`). A profile made in 2023 for works first added in 2016 shows 2016. See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* The [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) UTC timestamp of the last change to anything in the author object — including routine citation-count recomputation. See [Common attributes](/data/common-attributes/#updated_date).

## In the API

The Authors endpoint is at [`api.openalex.org/authors`](https://api.openalex.org/authors). Fetch a single author by ID — [`/authors/A5023888391`](https://api.openalex.org/authors/A5023888391) — or a list, and [filter](/api/filtering/), [search](/api/searching/), [sort](/api/sorting/), [group](/api/grouping/), and [page](/api/paging/) over the fields above. Authors with no works are hidden from list results by default. For the full list of endpoints see the [endpoints index](/api/endpoints/).
