---
title: "Curations"
updated: 2027-01-01
description: "What a curation is, who can file one, the states it moves through, and how an applied curation flows into the entity it corrects."
tags: ["reference"]
entity:
  example: "cur-9Fw3RtYxQ7nL"
---
A **curation** is a user-submitted correction to a [native entity](/data/native/) — a fact you're telling OpenAlex it got wrong. OpenAlex mints its native entities by inference: it [disambiguates authors](/data/authors/disambiguation/) from raw name strings, reads [affiliations](/data/raw-affiliation-strings/) off works, decides which [work](/data/works/) each authorship belongs to. That inference is sometimes wrong, and a curation is how you push back on it: *this authorship is mine*, *that work isn't mine*, *my name should be displayed like this*. Each curation records **who** changed **what**, **when**, and its status — and, once applied, flows into the entity it corrects. There is no manual review step: a curation you're allowed to make takes effect at the next data update. A curation's ID looks like `cur-9Fw3RtYxQ7nL`.

## Who creates it, what states it moves through, and how it flows back

Curations come from users, not from the pipeline, so they have no "About" provenance story. Instead:

### What you can curate

Curation today centers on **author corrections** — the entities most prone to disambiguation error. Five corrections are available, two that fix the authors attributed to a [work](/data/works/) and three that set fields on an [author](/data/authors/) profile:

- **`claim work`** — assign a misattributed authorship on a work to your author profile.
- **`remove from work`** — detach a work that isn't yours from your profile.
- **`modify display_name`** — change the displayed name on your author profile.
- **`modify orcid`** — set the right [ORCID](https://orcid.org/) on your profile, or detach a wrong one.
- **`modify current_institutions`**: say where you work now, or remove an institution you have left. OpenAlex never fills in [`current_institutions`](/data/authors/#current_institutions) from papers.

The mechanics — exact request bodies, the `property` anchor syntax, and how each action maps to a warehouse table — are documented in [Author curation](/api/author-curation/).

Site-wide curators can also correct a work's own fields: **`is_retracted`** (`true` or `false`), **`type`** (any [work type](/data/work-types/), e.g. `paratext`), **`is_xpac`** (`false` moves a work out of the [expansion corpus](/data/works/corpus/), so default works lists, filters and searches find it; `true` moves it in), **`is_pulled`** (`true` marks a work its publisher or host withdrew or removed when no record we read says so, `false` clears a wrong mark; see [pulled works](/data/works/pulled/)), **`language`** (the language the work's own text is written in, as a [language code](/data/languages/), e.g. `ko`), **`title`** (the work's title as the work itself gives it, one line, for a title that arrives garbled, cut, run together with a footnote, or missing) and **`publication_date`** (an ISO date, `YYYY-MM-DD`, with a bare year given as its 1 January, as the work's own pages state it). A `publication_date` curation is accepted only on a work with no Crossref or DataCite record: where the registrant has deposited a record, the work's date comes from that record and an error in it is corrected there, by the registrant. These use `entity` `works`, `action` `replace` and the new value as a plain string. Two more work fields can also be cleared: **`abstract`** takes `remove` only (value `null`), for an abstract that is really the article's full text, a fragment of it, or publisher boilerplate, and the page fields **`biblio.volume`**, **`biblio.issue`**, **`biblio.first_page`** and **`biblio.last_page`** take `replace` (the right value, 1 to 100 characters) or `remove` (value `null`) for a garbled one. The curated value wins over what OpenAlex computes from the work's records from the next nightly update on.

Site curators can also correct a few things no user can: a work's reference list (`referenced_works`), the work a work is part of (`parent_works`), a byline for a work whose records name no one (`byline`), one author's name or affiliation strings as a work prints them (`raw_author_name["…"]`, `raw_affiliation_strings["…"]`), which of a work's authors it prints as corresponding authors (`is_corresponding["…"]`, `true` or `false`), a [location](/data/locations/)'s `is_oa`, `license`, `pdf_url`, `version`, `landing_page_url` and `source_id`, a [source](/data/sources/)'s `is_oa` and `oa_flip_year`, and a name hidden from an author's `display_name_alternatives`.

A parent link is curated on the child work: `entity` `works`, `property` `parent_works`, `action` `add` (link the work to the work it is part of, such as a dictionary entry to its dictionary, when no record we read declares the link) or `remove` (take a link away, whichever record declared it), and as `value` the parent work's ID as a full URL (`https://openalex.org/W3028297738`). Each curation adds or removes one parent, and a work can't be its own parent. From the next nightly update on, the link shows in the child's [`parent_works`](/data/works/attributes/#parent_works) and in the parent's [`child_works_count`](/data/works/attributes/#child_works_count), with its `link_type` set as for a link a record declares: in a book, a chapter or a signed entry is a `subwork`.

### Who can file one

Curations are recorded against the signed-in OpenAlex user account that submits them. Two kinds of user can curate:

- **Claim owners** — a user who has claimed an author profile can curate *that* profile (and the works on it). Claim-owner edits that add works are rate-limited (1,000/day).
- **Site-wide curators** — users with site-wide access can curate **any** author with no claim ownership, and are uncapped.
- **Organization owners and curators** — can curate their institution's affiliation strings and an author profile they have claimed themselves. At a [member institution](/access/pricing/), they can also add and remove works, change the display name, and set or remove their own institution as the current one on the [profiles of its people](/access/fixing-errors/authors/#fixing-a-profile-that-isnt-yours) (1,000 edits per person per day, no ORCID edits). They can't change what the researcher curated on their own profile, or delete the researcher's curations. Other authenticated users get a `403`.

Every curation row carries the submitting `user_id`, so the audit trail of "who claimed what" is preserved even though it isn't surfaced on the public read API.

### The states it moves through

A curation is submitted and then either applied to the live data or not; nobody reviews it in between:

1. **Submitted.** The request lands as one row with `status: "pending"`, `is_applied: false` and `applied_at: null`. Submitting the same curation twice (same user, entity, entity_id, value, action) returns the existing row rather than creating a duplicate, so re-submitting is idempotent. A change that is already live is skipped, unless an earlier curation of the same item that says otherwise is still waiting: then the new one is recorded, and the newest wins.
2. **Applied.** Claims, removals and a work's own fields are picked up by the next nightly refresh of the pipeline, which starts at 03:00 UTC each day — so the change is usually live within one to two days ([what updates when](/how-to/when-corrections-go-live/)). Name, ORCID and current institution changes are applied by the daily rebuild of author profiles, which starts at 12:00 UTC. A new name or ORCID reaches each of your works one nightly refresh after that. When a curation is seen in the live data, its `status` becomes `applied`, `is_applied` flips to `true` and `applied_at` records the time.

The [`status`](#status) field says where each curation stands in one word; every OpenAlex surface (the website, the connector, this API) shows the same word.

Because curations are re-applied *every* cycle, a correction is **sticky**: a removed author stays removed even if the automated matcher tries to re-attach it on a later run.

### How an applied curation flows into the entity

A curation is laid over what the pipeline computes each night, not written into it. That makes it sticky, and makes the five author corrections reversible: delete one, and the next build serves what was there without it.

- A **work claim** sets the author on the matching authorship, so the work now appears on the claimed [author](/data/authors/) profile.
- A **work removal** clears the author from that authorship, so the work drops off the profile.
- A **display_name** change replaces the profile's displayed name, and the author's works are rebuilt so the new name shows on them too.
- An **orcid** change sets or detaches the profile's ORCID, and the author's works are rebuilt the same way.
- A **current_institutions** change adds an institution to the profile's list or takes it off. The author's works don't change.

The works a curation touches are re-exported to the search index, so the correction shows in search results, not just on the entity. For the step-by-step data flow (Postgres → per-type views → warehouse Delta tables → laid over the computed data), see [Author curation](/api/author-curation/#how-it-flows-under-the-hood).

## Attributes

A curation record is a compact statement of a correction: the target entity, the property to change, the change itself, and its status. The shape below is what the curation endpoint returns; see [Author curation](/api/author-curation/) for how each field is built.

### `id`
*String.* The curation's ID, e.g. `cur-9Fw3RtYxQ7nL`. Unlike native-entity [OpenAlex IDs](/data/common-attributes/#id), it is not a resolvable `openalex.org` URL.

### `user_id`
*String.* The ID of the user who submitted the curation, e.g. `user-4kZ8mQ2xVb7N`. This is the audit trail of who made the correction; it's stored on every row but not exposed on the public read API.

### `user_name`
*String.* The display name of the submitting user, e.g. `Casey M`.

### `entity`
*String.* Which native entity type the curation corrects — `works` (for claim / remove actions and work fields such as `type`) or `authors` (for display_name, orcid and current_institutions actions).

### `entity_id`
*String.* The OpenAlex ID of the specific entity being corrected, as a full URL, e.g. `https://openalex.org/W4404012345` for a work claim or `https://openalex.org/A5023888391` for a name change.

### `property`
*String.* The field on the target entity that the curation changes. For work claims this anchors the change to a specific byline — `authorships[raw_author_name="Smith, J."].author.id` — pinning the correction to one raw author name from the work. For work removals it's the non-positional `authorships.author.id`. For profile changes it's simply `display_name`, `orcid` or `current_institutions`; for a work's own field, the field's name (`is_retracted`, `type`, `is_xpac`, `is_pulled`, `language`, `title`, `publication_date`, `abstract`, `biblio.volume`, `biblio.issue`, `biblio.first_page`, `biblio.last_page`), and `parent_works` for the work a work is part of.

### `action`
*String.* What to do with the property — `replace` (claim a work, set a name or ORCID, set a work's own field), `add` (a current institution or a parent work) or `remove` (detach a work, an ORCID, a current institution or a parent work, or clear a work's `abstract` or `biblio.*` field).

### `value`
*String.* The new value the action applies, as a full URL where it's an entity (the author ID for a claim or removal, the institution ID for a current institution, the parent work's ID for `parent_works`), a plain string for a name change (`John Smith`), the ORCID as a full URL for an ORCID change (`https://orcid.org/0000-0002-0889-9220`), or the field's new value for a work's own field (`true` / `false` for `is_retracted`, `is_xpac` and `is_pulled`, a work type such as `paratext` for `type`, a language code such as `ko` for `language`, the full corrected title for `title`, an ISO date such as `1999-01-01` for `publication_date`, the corrected value for a `biblio.*` field, `null` when removing a work's `abstract` or `biblio.*` field).

### `created`
*String.* The [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) datetime the curation was submitted.

### `status`
*String.* Where the curation stands, one of:

- `pending`: waiting to take effect, either submitted under a week ago or not checked yet.
- `timed_out`: over a week old and checked at least once, but not seen in the live data yet. Not an error and not final: checks continue and it can still apply.
- `applied`: seen in the live data. It records that the change took effect; a later curation of the same item can change it again.
- `superseded`: a newer curation of the same item (by you or anyone else) says something different, so this one will never apply. [`superseded_by`](#superseded_by) names it.
- `not_applied`: the nightly data build won't apply it as it stands, and the live data doesn't show it either. Usually its target is gone: the work was merged into another or deleted, the author profile was deleted, or the name is no longer on the work's byline. [`walden.reason`](#walden) says which. No more checks run on it, but if a later build does serve the change, it turns `applied` by itself.

Filter with `?status=`, comma-separated for OR: `?status=pending,timed_out` lists everything still open.

### `superseded_by`
*String.* The ID of the newer curation that superseded this one, or `null` unless `status` is `superseded`.

### `walden`
*Object.* What the nightly data build did with this curation the last time it ran, or `null` until a build has seen it (curations of works' authors, affiliation strings, location fields, and author display names and ORCIDs; other kinds follow). Fields:

- `outcome`: `applied`, `outranked` (a newer curation of the same slot won), `ignored_by_policy`, `target_gone`, or `unsupported`.
- `reason`: why, for example `work_merged`, `work_deleted`, `profile_deleted`, `name_not_on_byline`, or `byline_name_changed` (applied, but the work now prints the name another way).
- `detail`: the work a merged work became (`via merge into W...`), or the ID of the curation that won.
- `effect_live`: whether the live data shows what the curation asked for.
- `run_date`: the date of the build that last changed this answer.

### `is_applied`
*Boolean.* Whether the curation has been seen applied to the live entity data. Starts `false` on submission and flips to `true` once it is; `status` says more (an unapplied row may be pending, timed out, superseded or not applied).

### `applied_at`
*String.* The [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) datetime the curation was applied, or `null` while it's still pending.

## In the API

Curations are submitted to `POST https://user.openalex.org/curations` — note the singular `user.` host — authenticated with your OpenAlex API key in the `Authorization: Bearer` header. The endpoint accepts a single JSON object or an array of them. Site curators can curate any author; a claim owner can curate their own claimed profile; organization owners and curators can curate their institution's affiliation strings and their own claimed profile, and at a member institution the profiles of its people; other authenticated users get a `403`. For the complete request shapes, the `property` anchor rules, and the under-the-hood data flow, see [Author curation](/api/author-curation/). For the full list of endpoints see the [endpoints index](/api/endpoints/).
