---
title: "Awards"
updated: 2026-12-23
description: "What an award (grant) is, where its data comes from, how OpenAlex matches grants to funders and works, and what every attribute on an award object means."
tags: ["reference"]
source_id: "api-reference/awards"
source_url: "https://developers.openalex.org/api-reference/awards"
source_updated: "2026-02-17"
entity:
  example: "G6193623415"
  api: "awards"
  linksTo:
    - "funders"
    - "works"
---
An **award** is a single research grant: a specific pot of money a [funder](/data/funders/) gave for a project, with a title, an amount, a period, and a lead investigator. Awards are the fine-grained link between funders and the [works](/data/works/) their money produced — where a funder answers "who paid," an award answers "which grant." OpenAlex tracks [over 15 million awards](https://api.openalex.org/awards). An award's OpenAlex ID looks like `G6193623415`; fetch one at [`api.openalex.org/awards/G6193623415`](https://api.openalex.org/awards/G6193623415).

## About

### Where grant data comes from

Awards are assembled from grant metadata published by funders and aggregators, tracked in [`provenance`](#provenance). The big sources are the grant-and-funder fields inside [Crossref](https://www.crossref.org/) work records (`crossref_work_funders`, `crossref_work.grants`), Europe PMC (`europepmc_work_funders`), the grant records funders register at Crossref themselves, each with its own grant DOI (`crossref_work`), and national grant databases published directly by funders — the [NIH RePORTER](https://reporter.nih.gov/) export (`nih_exporter`), Japan's KAKEN, the US [NSF](https://www.nsf.gov/) award search, the EU's CORDIS, UK Gateway to Research, and hundreds of others. OpenAlex normalizes these heterogeneous feeds into one award shape.

### Matching awards to funders and works

Two links make an award useful, and both are built by matching:

- **Award → funder.** Each award records the [funder](/data/funders/) that made it in [`funder`](#funder), matched to OpenAlex's funder list (see [Funders](/data/funders/#about)). The funder's own grant ID for the award is kept in [`funder_award_id`](#funder_award_id).
- **Award → works.** OpenAlex links each award to the [works](/data/works/) it funded in [`funded_outputs`](#funded_outputs), in two ways: by matching the grant numbers named in work metadata and in papers' own acknowledgments and funding statements, and from the lists of papers in funders' own grant records. The reverse view — every work an award funded — is at [`works_api_url`](#works_api_url).

### Failure modes

Because both links are matched, they can be incomplete: an award may list no works ([`funded_outputs_count`](#funded_outputs_count) of `0`) even when it funded some, if no paper or record we can read names the grant; conversely a work may be missing its award. They can also be wrong, for example when two funders use the same grant number. Fields also vary widely by source — a rich `nih_exporter` award carries amount, dates, scheme, and a lead investigator, while a bare Crossref grant may have little beyond a funder and a grant ID. Amounts arrive in the funder's own [`currency`](#currency); to compare or add up awards across currencies, use [`amount_usd`](#amount_usd).

## Attributes

This is the canonical dictionary of every attribute on an **award** object. Awards carry their own shape (they are grant records, not organizations), so most fields are award-specific; the shared [`id`](/data/common-attributes/#id), [`display_name`](/data/common-attributes/#display_name), [`created_date`](/data/common-attributes/#created_date), and [`updated_date`](/data/common-attributes/#updated_date) are documented once on [Common attributes](/data/common-attributes/).

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this award, e.g. `https://openalex.org/G6193623415`. See [Common attributes](/data/common-attributes/#id).

### `display_name`
*String.* The award's title, e.g. `Genetic analysis of dopaminergic neuron specification in C.elegans`. May be `null` when the source supplied no title. See [Common attributes](/data/common-attributes/#display_name).

### `description`
*String.* A longer abstract or narrative of the funded project, when the source provides one.

### `funder`
*Object.* The [funder](/data/funders/) that made this award, dehydrated: `id`, `display_name`, `ror`, and `doi` (the Funder DOI). Filter on `funder.id` or `funder.ror`, or by the funder's country with `funder.country_code` (looked up at query time).

**We recommend not relying on `funder.doi`.** It's there for historical reasons: it's the funder's ID in the Crossref Open Funder Registry (e.g. `https://doi.org/10.13039/501100002428` for the Austrian Science Fund), which [Crossref plans to retire in favor of ROR](https://www.crossref.org/blog/open-funder-registry-to-transition-into-research-organization-registry-ror/). You can still filter on it, but use `funder.id` or `funder.ror` instead (`funder.ror` is `null` when the funder has no ROR ID). If all you have is a Funder DOI, look up the funder to get its other IDs: [`api.openalex.org/funders/doi:10.13039/501100002428`](https://api.openalex.org/funders/doi:10.13039/501100002428). Don't confuse it with the award's own [`doi`](#doi), which identifies the grant.

### `funder_award_id`
*String.* The funder's own identifier for this grant (e.g. an NIH grant number like `R01NS050266`). This is what appears in a work's grant metadata. The `funder_award_id` filter ignores case and also matches [`alternate_funder_award_ids`](#alternate_funder_award_ids), so `awards?filter=funder_award_id:5R01DE022069-03` finds the NIH project `R01DE022069`. Put a number that contains a space in double quotes (`funder_award_id:"P60 AR048098"`): an unquoted space means AND.

### `alternate_funder_award_ids`
*List.* Other numbers this award is known by, each matched by the [`funder_award_id`](#funder_award_id) filter. For an NIH project (NIH and its institutes): the year-specific numbers of the yearly records it was folded from (e.g. `5R01DE022069-03` on `R01DE022069`) and the spellings papers credit it with (`DE 22069`). For a funder's own record that duplicate grant records were merged into (e.g. the Research Council of Norway's `rcn-foriss-251112`): the numbers those records showed (`251112`, `NFR 251112/F20`). One entry per number up to case; a list of several numbers written as one is left out. Every other award has `[]`, which does not mean it has no other number. It has no filter, sort or group-by of its own.

### `funder_scheme`
*String.* The funder's grant scheme or mechanism (e.g. `R01`, `F32` for the NIH), when supplied.

### `funding_type`
*String.* The kind of funding (e.g. `research`, `fellowship`), when supplied. Filterable and groupable.

### `research_scope`
*Object.* Whether the award pays for research, since some funders also pay for teaching, services or aid: `{is_research, basis, tier}`. `null` when we haven't assessed the award, as for every award known only from a paper's acknowledgments.

- `is_research`: `true`, `false`, or `null` when we can't tell.
- `basis`: what decided it. `funder_default` (everything in that funder's data is treated alike), `programme_rule` (the grant's programme, type or title), `sector_code` (the funder's own research code), `recipient_type` (a research funder's grant to an organization that doesn't do research, so `is_research` is `null`) or `unknown`.
- `tier`: how strong the evidence for `true` is, from 1 (a research funder) through 2 (a research programme or code) to 4 (only the title says so); 3 isn't used. `null` otherwise.

Filter and group by `research_scope.is_research` or `research_scope.basis`. Awards lists include every award unless you filter.

### `amount`
*Float.* The monetary amount of the award, in [`currency`](#currency). May be `null`. Filterable and sortable but not groupable.

### `currency`
*String.* The [ISO 4217](https://en.wikipedia.org/wiki/ISO_4217) currency code for [`amount`](#amount) (e.g. `USD`).

### `amount_usd`
*Float.* The [`amount`](#amount) in US dollars, converted at the exchange rate on the award's start date and not adjusted for inflation. Use it to compare, sort or add up awards across currencies. `null` when the award has no `amount` or `currency`, or when we have no exchange rate for it: there's no start date or year, or our rates don't cover it (a start still ahead, or before 1999 for euros). Filterable and sortable but not groupable.

### `amount_usd_basis`
*String.* How [`amount_usd`](#amount_usd) was worked out: `usd_native` (the amount was already in US dollars), `daily_rate` (the last exchange rate published on or before the start date) or `annual_average` (the average rate for the start year, used when there is no daily rate for that date or only the year is known). `null` when `amount_usd` is. Filterable, sortable and groupable.

### `amounts_by_year`
*List.* The award's money year by year, where the funder publishes it: one object per funded year, `{year, amount, currency, funder_award_id}`, in year order. Today only NIH projects carry it (NIH and its institutes); every other award has `[]`.

For an NIH project, `year` is NIH's fiscal year (FY2020 runs October 2019 to September 2020), `amount` is that year's total cost in `currency`, and `funder_award_id` is that year's own NIH number (e.g. `5r01ca176624-03`). A supplement or an amended application is its own entry, so a fiscal year can appear more than once. When the project shows an [`amount`](#amount), the yearly amounts add up to it exactly. A project with no `amount` still lists the years we hold: NIH publishes no cost for its in-house projects before FY2007 (those years have `amount: null`) and none before FY1985, so we show no total for such projects rather than a short one. A year NIH publishes after we grouped the project's years (mostly FY2026 for now) is its own award, with its own `amount`, until it is grouped in, so a list can end a year early. Returned only: not filterable, sortable or groupable.

### `start_date`
*String.* The award's start date, as an [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) date.

### `start_year`
*Integer.* The year the award started. Filterable, sortable, and groupable.

### `end_date`
*String.* The award's end date, as an [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) date; may be `null` for open-ended or unreported awards.

### `end_year`
*Integer.* The year the award ended. Filterable, sortable, and groupable.

### `funded_outputs`
*List.* OpenAlex IDs of the [works](/data/works/) this award funded (see [Matching awards to funders and works](#matching-awards-to-funders-and-works)). Shows the first 100; [`funded_outputs_count`](#funded_outputs_count) has the full number and [`works_api_url`](#works_api_url) lists them all. Can be empty even for a real grant.

### `funded_outputs_count`
*Integer.* The number of [`funded_outputs`](#funded_outputs). Filterable and sortable.

### `parent_awards`
*List.* The larger awards this one sits under, as the funder reports them. Usually `[]`: only a few funders publish these links. Each entry has `id`, `display_name`, `funder`, `asserted_by` (who reported the link, `funder` today) and `relationship`:

- `component`: one part of a larger grant, such as an NIH center's subproject.
- `sub_award`: money a grantee passed on to another organization. The sub-award's [`funder`](#funder) is the grantee.

A sub-award's money comes out of its parent's [`amount`](#amount), so counting both counts it twice. Leave sub-awards out (`parent_awards.relationship:!sub_award`) when you add up amounts across funders. Amounts are as reported, and a few sub-awards show more than their parent.

Filter on `has_parent_award`, `parent_awards.id`, `parent_awards.funder.id` or `parent_awards.relationship`.

### `sub_awards`
*List.* The reverse of [`parent_awards`](#parent_awards): the awards that sit under this one, in the same shape. Shows the first 100; [`sub_awards_count`](#sub_awards_count) has the full number, and `awards?filter=parent_awards.id:G4271085064` lists them all. In the [snapshot](/access/snapshot/#how-the-snapshot-differs-from-the-api), `sub_awards` stops at 100 too and `sub_awards_full` holds them all. Filter on `sub_awards.id`, `sub_awards.funder.id` or `sub_awards.relationship`.

### `sub_awards_count`
*Integer.* The number of [`sub_awards`](#sub_awards); `0` for most awards. Filterable and sortable.

### `doi`
*String.* A DOI for the grant itself, when the source assigns one (common for CORDIS awards); often `null`. Given as a full URL (`https://doi.org/10.3030/649261`). The `doi` filter takes the URL or the bare DOI, in any case: `filter=doi:10.3030/649261`.

### `landing_page_url`
*String.* A URL to the funder's public page for this grant (e.g. a NIH RePORTER project page).

### `proposals`
*List.* Where you can read the funded proposal, for the [few awards](https://api.openalex.org/awards?filter=has_proposal:true) whose proposal is public; `[]` otherwise. Each entry has `url` (the document or its page), `work_id` (the proposal's OpenAlex [work](/data/works/), or `null`), `source` (`ogrants` for [Open Grants](https://www.ogrants.org/), `datacite_proposal` for a deposit with a DOI, such as one on Zenodo, or `curated`) and `asserted_by` (who matched it to the award: `reviewer` or `curator`). Filter on `has_proposal`.

### `provenance`
*String.* The data source this award was built from (e.g. `nih_exporter`, `crossref_work_funders`, `cordis`). See [Where grant data comes from](#where-grant-data-comes-from). Filterable and groupable. Two kinds of Crossref value mean different things. `crossref_work_funders` and `crossref_work.grants` (like `europepmc_work_funders` and `datacite_work_funders`) mean the award was built from an award ID that a work's funding metadata named, so it carries little beyond the funder and the ID. `crossref_work` is the grant record the funder itself registered at Crossref, with a grant DOI (e.g. `10.3030/101000790`); it comes from the funder, not from a paper, so it can list no works.

### `lead_investigator`
*Object.* The award's principal investigator: `given_name`, `family_name`, `orcid`, `role_start`, an `affiliation` as the funder wrote it (`name`, `country`, `ids`), the matched OpenAlex [`author`](/data/authors/) (`id`, `display_name`, `orcid`), and the [`institutions`](/data/institutions/) the affiliation matched (a list; `null` or `[]` when none did). Fields may be `null`; `author` is `null` unless we could match the person with confidence. Filter on the dotted subfields (`lead_investigator.orcid`, `lead_investigator.family_name`, `lead_investigator.author.id`, `lead_investigator.institutions.id`, `lead_investigator.affiliation.country`, and so on). Name filters (`given_name`, `family_name`, `affiliation.name`) match the words in order, in any case: `lead_investigator.family_name:hayashi` finds Hayashi. Put a name with spaces in quotes to match it as one phrase (`lead_investigator.affiliation.name:"Kent State University"`); without quotes each word must appear.

### `co_lead_investigator`
*Object.* A co-principal investigator, in the same shape as [`lead_investigator`](#lead_investigator), or `null`.

### `investigators`
*List.* The award's investigators as the source lists them, each in the [`lead_investigator`](#lead_investigator) shape, or `null`. Some sources list only the additional people here and others list everyone, so the lead can appear here too. To find the awards we've matched to a person, in any role, filter on `investigators.author.id`: it also checks the lead and co-lead. `investigators.institutions.id` does the same for their institutions.

### `institution_awarded`
*List.* The [institutions](/data/institutions/) that received the award, each dehydrated (`id`, `display_name`, `ror`, `country_code`, `type`, `lineage`). Filter on the dotted subfields (`institution_awarded.id`, `institution_awarded.ror`, `institution_awarded.country_code`, `institution_awarded.type`), or on `institution_awarded.lineage` to include the awards of an institution's units.

### `recipients`
*List.* The organizations that received the money, where the funder's data names them, including ones that aren't in OpenAlex. `[]` for most awards. [`institution_awarded`](#institution_awarded) covers many more awards, but neither list contains the other, so check both to find an institution's awards. Shows the first 100; the filters `recipients.id` and `recipients.ror` search them all. In the [snapshot](/access/snapshot/#how-the-snapshot-differs-from-the-api), `recipients_full` holds them all. Each entry has:

- `id`, `display_name`, `ror`, `country_code`: the [institution](/data/institutions/) we matched. With no match, `id` is `null` and `display_name` is the funder's own wording.
- `roles`: the organization's part in the award (e.g. `lead`, `partner`, `implementing`).
- `share`: its share of the money, from 0 to 1, when the funder gives one; usually `null`.
- `basis`: how the entry was matched. `affiliation_matcher` (by its name and address), `institution_name` (by its exact name) or `funder_reported` (not matched to an institution).
- `asserted_by`: who named the organization (`funder` today).

### `recipient_countries`
*List.* The countries the money went to, each `{country_code, share, amount_usd, basis}`. `share` runs from 0 to 1, split equally when the funder doesn't say, and `amount_usd` is that share of the award's [`amount_usd`](#amount_usd). `basis` is the best evidence we have: `funder_reported` (the funder names the country), then `place_of_performance` (where the work is done), then `organisation_location` (where the recipient is based). `[]` for most awards, even some whose recipient we know, and for all NIH and NSF awards so far: to count awards by country, `institution_awarded.country_code` covers many more. Filter and group by `recipient_countries.country_code`, `recipient_countries.continent` or `recipient_countries.basis`; `has_recipient_country:true` finds awards with at least one.

### `recipient_regions`
*List.* The regions the money went to, for awards whose funder names a region instead of, or as well as, a country (mostly aid agencies): `{code, vocabulary, display_name, share}`, e.g. code `298`, "Africa, regional". `vocabulary` says whose codes they are (`oecd_dac_region` today). Filter and group by `recipient_regions.code`.

### `primary_topic`
*Object.* The top-ranked [topic](/data/topics/) inferred for the award, with its `subfield`, `field`, and `domain` — the same shape as a [work's](/data/works/attributes/#primary_topic). May be `null`.

### `topics`
*List.* Up to three ranked [topics](/data/topics/) for the award, each with a `score` and its subfield/field/domain. May be `null`.

### `keywords`
*List.* Short phrases saying what the award is about ([keywords](/data/keywords/)), each with a `score`, as on [works](/data/works/attributes/#keywords). Read from the award's own title and description, so it's empty when the source gave neither, or too little to go on. Filter on `keywords.id`.

### `sustainable_development_goals`
*List.* The UN [Sustainable Development Goals](/data/sdgs/) the award addresses (`id`, `display_name`, `score`), tagged from its title and description the same way as [works](/data/works/attributes/#sustainable_development_goals). Filter on `sustainable_development_goals.id`.

### `works_api_url`
*String.* A ready-made API URL listing every [work](/data/works/) this award funded (i.e. `works?filter=awards.id:<id>`). A convenience link, not a stored value.

### `created_date`
*String.* The date this award was added to OpenAlex (`YYYY-MM-DDTHH:MM:SS.sssZ`, an ISO 8601 date and time in UTC). See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* The [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) UTC timestamp of the last change to this award object. See [Common attributes](/data/common-attributes/#updated_date).

## In the API

The Awards endpoint is at [`api.openalex.org/awards`](https://api.openalex.org/awards). Fetch a single award by ID — [`/awards/G6193623415`](https://api.openalex.org/awards/G6193623415) — or a list, and [filter](/api/filtering/), [search](/api/searching/), [sort](/api/sorting/), [group](/api/grouping/), and [page](/api/paging/) over the fields above. To find every award from a given [funder](/data/funders/), filter on `funder.id`; to find the [works](/data/works/) an award funded, filter works on `awards.id`. For the full list of endpoints see the [endpoints index](/api/endpoints/).
