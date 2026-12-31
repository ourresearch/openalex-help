---
title: "Clinical trials"
updated: 2026-12-30
description: "What a clinical trial is in OpenAlex, how registry records become one trial, how trials link to works, sponsors, investigators, funders and grants, what OpenAlex carries from the registries and what it leaves out, and what every attribute on a trial means."
tags: ["reference"]
entity:
  example: "R1000112421"
  api: "clinical-trials"
  linksTo:
    - "works"
    - "institutions"
    - "authors"
    - "funders"
    - "awards"
---
A **clinical trial** is a study of people that is registered in a public trial registry: an interventional trial that tests a drug, a device, a surgery or a change in behavior, or an observational study that follows people without assigning one. Trials are where medical research reaches patients, and they are counted, funded and cited as trials, so OpenAlex holds them as their own entity, linked to the [works](/data/works/) that report their results and to the [institutions](/data/institutions/), [investigators](/data/authors/), [funders](/data/funders/) and [grants](/data/awards/) behind them. OpenAlex holds about 655,000 clinical trials from [eight registries](#where-the-data-comes-from): ClinicalTrials.gov, ISRCTN, and the national registries of Germany, France, Switzerland, Canada, Taiwan and Argentina. A trial's OpenAlex ID looks like `R1000112421`; fetch one by that ID or by its registry number, [`api.openalex.org/clinical-trials/nct:NCT01131676`](https://api.openalex.org/clinical-trials/nct:NCT01131676).

## About

### One trial, every registry record

Large trials are often registered more than once, in a different registry for each region they recruit in: RECOVERY, the COVID-19 treatment trial, is registered in ISRCTN, ClinicalTrials.gov, the EU's register and France's. OpenAlex keeps one record per trial and puts each registry record of it inside, in [`registrations`](#registrations), the way a [work](/data/works/) keeps each copy of itself in its `locations`. A paper that names two of a trial's numbers links to the one trial, and counting trials counts each study once.

One registration leads. It is the ClinicalTrials.gov record when there is one; otherwise a record in ISRCTN or DRKS, which register whole trials; and a national registry's record only when nothing else registers the trial, one that says it covers the whole trial before one about a country's part. Among records of one kind, the earliest leads. It supplies the trial's top-level title, status, dates, enrollment, design and lists, as one consistent snapshot, never mixed from several registries. Every registration keeps its own registry's values, so when registries disagree (RECOVERY's enrollment differs between registries) you see each value beside its source. A few fields combine all registrations: [`ids`](#ids), the earliest [`registration_date`](#registration_date) and [`results_posted_date`](#results_posted_date), [`countries`](#countries), [`alternate_titles`](#alternate_titles), [`funders`](#funders), [`awards`](#awards) and the links to works.

The national registries of France (ECLAIRE), Switzerland (HumRes), Canada (Health Canada), Taiwan and Argentina (RENIS) record a trial's part in their own country: its status there, its sites there, its participants there. When one of them leads, the trial's status, dates and enrollment are `null` unless the registry says the value is for the whole trial, as Argentina's and Taiwan's records sometimes do, and the country's own values are on its [registration](#registrations). Its sites and countries are a minimum: the trial may recruit elsewhere too.

Most trials have one registration; about one in twenty has more. A trial's numbers in registries OpenAlex doesn't hold, which its records list, are in [`secondary_ids`](#secondary_ids) as printed, so `filter=secondary_ids:2009-016178-33` finds a trial by its EU number. Other registries' own records join as those registries open their data.

### The ID, and lookups by registry number

Deciding that several registry records are one trial is a judgment call, so OpenAlex mints the trial its own ID, as it does for every [native entity](/data/native/): `https://openalex.org/R1000112421`. Two registry records join when they share a number or a sponsor's protocol code and the rest of what they say agrees. When that isn't clear, an AI model reads both records, and they join only if it is sure they are the same trial. A like title alone is never enough. [How registrations are grouped](https://github.com/ourresearch/openalex-clinical-trials/blob/main/docs/grouping-registrations.md) has the full rules and how often they are right.

You can also look a trial up by the number of any registry record OpenAlex holds for it, written with its registry's key from [`ids`](#ids): `/clinical-trials/nct:NCT04381936`. Numbers that carry their registry's prefix also work bare (`/clinical-trials/NCT04381936`). An old ClinicalTrials.gov number that the registry has since merged into another redirects to the trial. A number that two trials claim resolves to neither, and a number OpenAlex knows only because a record cites it isn't an ID: find it with the [`secondary_ids`](#secondary_ids) filter.

Groupings can be wrong, and are fixed the way works are. When two trials turn out to be one, the newer ID redirects to the older one, as [merged works](/api/get-single-entities/#merged-entities) do. When a registration was grouped by mistake, it leaves with the ID it had before, or a new one. A trial ID is never given to a different trial.

### Links to works

OpenAlex looks for two things in a paper: does it name the trial, and does it report the trial's results?

- **It names the trial** when it prints the trial's registry number, whatever else the paper is: a results paper, a review, a meta-analysis. The trial counts these works in [`cited_by_count`](#cited_by_count).
- **It reports the trial's results** when it says what happened to the participants: the main results, or a secondary, follow-up or pooled analysis. The trial lists these works in [`results_works`](#results_works).

The paper "[Lecanemab in Early Alzheimer's Disease](https://api.openalex.org/works/W4310461604)" prints the numbers of four trials, so all four count it. It reports the results of one, [Clarity AD](https://api.openalex.org/clinical-trials/nct:NCT03887455), so only that trial lists it as a results paper.

Most results papers print their trial's number. OpenAlex knows the others only because the registry lists them, and they count in `cited_by_count` too.

A paper that says only who took part, or how they were recruited, doesn't report results. For EMPA-REG OUTCOME, the trial of empagliflozin in type 2 diabetes, [the 2015 paper](https://openalex.org/W2146264128) on heart attacks, strokes and deaths is a results paper. [The 2014 paper](https://openalex.org/W2319099616) on who had enrolled is not. The exception is a trial that sets out to measure recruitment itself, such as a feasibility trial, or the number of cases found, such as a screening trial.

A trial's published protocol doesn't report results either. It counts in `cited_by_count` when it prints the trial's number. Most protocols have the [study design](/data/study-designs/) `study-protocol`, which misses about one in twelve.

The other way round, a trial's registry records cite background reading. Those works are in [`referenced_works`](#referenced_works).

Links come from two places: the papers a registry lists for its trial (matched to works by PMID, then DOI), and works that print the trial's registry number in their metadata, title, abstract or full text, or cite its registry record. A number a paper prints before the trial was registered doesn't count. Every paper linked to a trial is checked for results before the link is in OpenAlex. Rules settle many of them from facts no model produced, such as MEDLINE's publication types (a review or a letter is taken not to report results). For the rest, a language model reads the trial's facts and the work's title and abstract. When the number is only in the full text, it reads the text around the number too.

We use a way of finding results papers only once an independent judge (an AI model) has graded a sample that the method was never tuned on, and found at least 95% of it right. For numbers printed in a paper, the bar is 98%. Ways that miss the bar are left out. In the latest test, the judge agreed with about 98% of the results papers. The other way round, about 5% of the papers that OpenAlex links to a trial and says do not report its results do report them, or 11% if you leave out reviews and letters. Where people had searched by hand and found a results paper for a trial, OpenAlex had one for about three of every four trials. [Which papers report a trial's results](https://github.com/ourresearch/openalex-clinical-trials/blob/main/docs/linking-papers.md) has the rules, the tests and the known weak spots. Results papers that print no trial number, and that no registry lists, are missed. So a trial with no `results_works` has no results paper that OpenAlex could find, which is not the same as none published.

### Sponsors, sites and investigators

Registries print organizations and people as names. OpenAlex keeps each name and, beside it, the [institution](/data/institutions/) or [author](/data/authors/) it matched, with an `id` of `null` when nothing matched: sponsors and sites are `{institution, raw_institution_name}`, as a work's location is `{source, raw_source_name}`, and each investigator has the shape of a work's [authorship](/data/authorships/). Sponsors and sites are matched to institutions only where the name matches one institution clearly, so about one lead sponsor in seven stays unmatched, mostly names that lead only a few trials. Codes that companies use for their sites stay as printed. Investigators are matched to author profiles the way a work's bylines are, best effort, with the trial's affiliations and results papers as evidence, so a researcher's trials appear with their works: `clinical-trials?filter=author.id:A…`.

The lead sponsor (`is_lead: true` in [`sponsors`](#sponsors)) is the organization responsible for the trial; the other sponsors, the registry's collaborators, help run or pay for it. [`awards`](#awards) come from the grant numbers a registry lists, matched to our [awards](/data/awards/). [`funders`](#funders) come from the registry's funding field (ISRCTN and the German register have one), from those grant numbers, and from sponsors that are themselves public or charity funders, such as the Medical Research Council or the Gates Foundation. A drug company, university or hospital that sponsors a trial is its sponsor, not its funder, unless a registry says it paid.

Investigators are not authors of the trial: running a trial doesn't add to an author's works count. Their roles (principal investigator, study chair, study director, sub-investigator, scientific contact) are [contributor roles](/data/contributor-roles/). OpenAlex carries investigators' names, roles and affiliations as the registry publishes them, and never publishes their email addresses or phone numbers.

### Results, posted and published

Two facts say whether a trial's results are out. [`results_posted_date`](#results_posted_date) is when results were first posted to a registry (filter `has_posted_results:true`). [`results_works`](#results_works) are the papers that report them. A trial that finished more than a year ago with neither is one for which no posted or linked results were found in the sources OpenAlex covers:

```
https://api.openalex.org/clinical-trials?filter=status.id:completed,to_primary_completion_date:2025-12-29,has_posted_results:false,results_works_count:0
```

OpenAlex doesn't mark trials as late or non-compliant: whether a trial must report, and by when, depends on the law where it runs and on facts registries don't fully show.

### Facts only, CC0

Like everything in OpenAlex, trials are [CC0](https://creativecommons.org/publicdomain/zero/1.0/). OpenAlex carries the facts of each registry record (numbers, dates, statuses, phases, counts, places, and the names of the trial, its conditions, interventions, outcomes, sponsors and sites) and keeps the prose the registrant wrote out of the record: the brief summary, the detailed description, the eligibility criteria text, the descriptions of arms and interventions, and the reason a trial stopped. That text is under its registry's terms, not CC0, so OpenAlex keeps it apart, as a separate document per trial under its registry's licence, the way it keeps a work's PDF apart from the work: [`has_content`](#has_content) says whether a trial's document is available and [`content_urls`](#content_urls) where. The registry's own page, linked from each registration's `landing_page_url`, always has it. Search runs on titles, conditions, interventions and outcome names.

### Where the data comes from

Trial records come from eight registries, each under its own terms. OpenAlex takes the facts of each record ([above](#facts-only-cc0)) and credits each registry as its terms ask. The dates are when OpenAlex last obtained each registry's data, as of this page's last update:

| Registry | What OpenAlex holds from it | Terms | Credit | Fetched | Last obtained |
|---|---|---|---|---|---|
| [ClinicalTrials.gov](https://clinicaltrials.gov/) | Trials and observational studies worldwide | [Public domain](https://clinicaltrials.gov/about-site/terms-conditions) | Source: ClinicalTrials.gov, U.S. National Library of Medicine | Every night | 2026-12-28 |
| [ISRCTN](https://www.isrctn.com/) | Trials worldwide | [CC0 1.0 or by permission](https://www.isrctn.com/page/terms) | Source: ISRCTN registry | Every night | 2026-12-23 |
| [DRKS (Germany)](https://drks.de/search/en) | Trials registered in Germany from 2025, the ones its licence covers | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Source: BfArM - German Clinical Trials Register (DRKS), CC BY 4.0 | Every week | 2026-12-13 |
| [ECLAIRE (France)](https://eclaire-api.sante.gouv.fr/documentation?filename=doc_technique.pdf) | Clinical trials authorized in France | [Open data (no licence named)](https://www.sante.fr/conditions-generales-dutilisation) | Source : ECLAIRE, ministère chargé de la Santé | Every week | 2026-12-13 |
| [HumRes (Switzerland)](https://www.humanforschung-schweiz.ch/en/trial-search/) | Clinical trials authorized in Switzerland | [Open terms of use](https://www.humanforschung-schweiz.ch/en/legal-notice/) | Source: Human Research Switzerland | Every week | 2026-12-13 |
| [Health Canada's Clinical Trials Database](https://clinical-trials-search.canada.ca/en/search) | Drug trials Health Canada authorized | [Open Government Licence - Canada](https://open.canada.ca/en/open-government-licence-canada) | Contains information licensed under the Open Government Licence - Canada. | Every week | 2026-12-13 |
| [Taiwan FDA drug clinical trials](https://data.gov.tw/dataset/177198) | Drug trials approved in Taiwan | [Open Government Data License, version 1.0](https://data.gov.tw/license) | 衛生福利部食品藥物管理署 [2026] 台灣藥品臨床試驗現況資料集 | Every week | 2026-12-13 |
| [RENIS (Argentina)](https://datos.salud.gob.ar/dataset/registro-nacional-de-investigaciones-en-salud-renis) | The trials and regulated studies in Argentina's register of health research | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Fuente: Registro Nacional de Investigaciones en Salud (RENIS), Ministerio de Salud de la Nación, CC BY 4.0 | Every week | 2026-12-13 |

Each registration's `last_updated_date` is the date its registry last updated that record, and the trial's [`updated_date`](#updated_date) is when OpenAlex last processed it.

OpenAlex changes the registry's records in these ways, and no others:

- **Grouped:** registry records of one trial are one trial ([above](#one-trial-every-registry-record)); the top level shows the primary registration.
- **Left out of the record:** the registrant's prose ([above](#facts-only-cc0)); contacts' names, emails and phone numbers; expanded-access records, which are not studies; the results data tables; arm types and the design details only ClinicalTrials.gov records (primary purpose, intervention and observational models, time perspective). The secondary IDs' kinds are dropped too: [`secondary_ids`](#secondary_ids) keeps each number as printed.
- **Mapped to vocabularies:** statuses to [trial statuses](/data/trial-statuses/) and intervention types to [intervention types](/data/intervention-types/), both ClinicalTrials.gov's own lists, with a table of [every status word](/data/trial-statuses/#how-registries-words-become-a-status) and [every type word](/data/intervention-types/#how-registries-words-become-a-type) (a word that fits no value, or more than one, becomes `null`), study types to [study designs](/data/study-designs/), officials' roles to [contributor roles](/data/contributor-roles/), and sponsor classes to institution types (industry to `company`; NIH, federal and other government to `government`).
- **Normalized:** phases become numbers (Early Phase 1 is `0`; a phase 1/2 trial gets `[1, 2]`); masking becomes a count of the parties blinded, plus a yes or no ([`is_masked`](#is_masked)) that compares across registries; investigators' names lose their titles and credentials; dates given to the month are padded to the first day, with a `_precision` field, and "anticipated" or "actual" becomes `_is_estimated`; ages become numbers of years; sex becomes `accepts_female` and `accepts_male`; country names become ISO codes; other registries' numbers become [`ids`](#ids) keys.
- **Matched:** sponsors and sites to [institutions](/data/institutions/), investigators to [authors](/data/authors/), grant numbers to [awards](/data/awards/), and the papers the registry lists to [works](/data/works/).

### What an empty value means

Every field is filled for every trial before it is served, so an empty value is never "not processed yet", with one exception, the first below:

- A `null` [`primary_topic`](#primary_topic) and empty [`topics`](#topics), [`keywords`](#keywords) and [`sustainable_development_goals`](#sustainable_development_goals): the trial's text is too short to classify, or the trial is new. OpenAlex classifies new and changed trials once a week.
- An institution or author with `id: null` beside a printed name: we looked, and no match was certain.
- A `null` [`eligibility`](#eligibility), [`masking`](#masking), date or count: the registry gave none, or withheld it. HumRes, ECLAIRE, Health Canada and Taiwan print no registration date, and RENIS's open file leaves it out, so a trial only they hold has no [`registration_date`](#registration_date).
- A `null` [`status`](#status), dates and [`enrollment`](#enrollment) on a trial a national registry leads: the registry describes the trial's part in one country, and that country's values are on its registration ([above](#one-trial-every-registry-record)).
- A sponsor whose `institution` is `null`, with a printed name: the sponsor is a person.
- A `null` [`status`](#status) with a [`last_known_status`](#last_known_status): the registry's last word is out of date, so nobody has said where the trial stands now.
- A `null` [`status`](#status) and a `null` [`last_known_status`](#last_known_status): the registry states no status, its word doesn't say which of the [trial statuses](/data/trial-statuses/#when-a-trial-has-no-status) it means, or nobody confirmed it.
- An intervention whose `type` is `null`: the registry states no type, or only a mix. `other` is different: the registry itself says Other.
- An empty list of outcomes with a `null` count: the trial's primary registration isn't ClinicalTrials.gov's, the only registry whose outcomes OpenAlex reads (see [`primary_outcomes`](#primary_outcomes)). With a count of `0`, the registry lists none.
- `is_lead` `null` on every sponsor: the registry lists several sponsors and doesn't say which leads.
- An empty list ([`sponsors`](#sponsors), [`phases`](#phases), [`funders`](#funders), [`results_works`](#results_works), [`sites`](#sites)): none given or found. An empty [`funders`](#funders) list can also mean the registry names a funder that we couldn't match to one of ours. Lists are never `null`.
- A `null` `_is_estimated`: the registry doesn't say whether the date is a plan.

### Failure modes

A trial record is what its registrant wrote, and registrants update it unevenly. A status can be out of date for [up to two years](/data/trial-statuses/#when-a-trial-has-no-status) before it becomes `null`; many dates and enrollments are plans (check `_is_estimated` and [`enrollment_is_estimated`](#enrollment_is_estimated)); sponsor names are spelled many ways. Matching fills institutions, authors and awards only where it is sure, so a filter on `lead_sponsor.id` misses trials whose sponsor name is still unmatched: `lead_sponsor.type` and searches on the printed names (`sponsors.raw_institution_name.search`) catch more. Investigators are matched best effort, as works' authors are, so a few are matched to the wrong profile. A paper that never names its trial's number, and that the registry doesn't list, has no link yet. Topics, keywords and Sustainable Development Goals are a model's reading of a short text, so some are wrong: in a test on about 1,500 trials, 83% shared a topic with one of the trial's own papers.

## Attributes

This is the canonical dictionary of every attribute on a **clinical trial** object. Where a trial has the same thing as a work, it takes the work's name and shape: [`investigators`](#investigators) are authorships, [`registrations`](#registrations) are locations, and [`funders`](#funders), [`awards`](#awards), [`mesh`](#mesh), [`study_designs`](#study_designs) and the topics are the same as on works. The shared [`id`](/data/common-attributes/#id), [`display_name`](/data/common-attributes/#display_name), [`created_date`](/data/common-attributes/#created_date) and [`updated_date`](/data/common-attributes/#updated_date) are documented once on [Common attributes](/data/common-attributes/).

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this trial, e.g. `https://openalex.org/R1000112421`. Trial IDs start with `R` (for "registered trial"). See [The ID, and lookups by registry number](#the-id-and-lookups-by-registry-number) and [Common attributes](/data/common-attributes/#id). Filterable.

### `ids`
*Object.* The trial's number in each registry whose record OpenAlex holds (see [`registrations`](#registrations)), plus its `openalex` ID and its [`doi`](#doi) if it has one: `{"openalex": "https://openalex.org/R1000112421", "nct": "NCT01131676"}` for EMPA-REG OUTCOME. Numbers are bare, as papers print them. The keys are the registries' own short names. OpenAlex holds the records of eight registries: `nct` (ClinicalTrials.gov), `isrctn`, `drks` (Germany), `eclaire` (France), `humres` (Switzerland), `healthcanada` (Canada, its control number), `tfda` (Taiwan) and `renis` (Argentina). Registries still to come keep their own short names too, such as `eudract` and `ctis` (the EU's two registers), `chictr`, `anzctr`, `ctri` and `jrct`. A key appears only when OpenAlex holds that registry's record of the trial. A number a registry record only cites, such as the EU number a ClinicalTrials.gov record lists, is not here: it is in [`secondary_ids`](#secondary_ids), as printed. Filter on any key, `ids.nct:NCT01131676`, with up to 100 numbers joined by `|`.

### `secondary_ids`
*List of strings.* Every other identifier the registry lists for the trial, as printed: the sponsor's protocol number first (what companies and regulators call the trial), then the registry's secondary IDs in its order, e.g. `["1245.25", "2009-016178-33"]` for EMPA-REG OUTCOME. They are plain strings, with no label for what kind of number each is. Numbers from other registries are also in [`ids`](#ids), written the standard way; grant numbers also feed [`awards`](#awards) when they match one. `secondary_ids:1245.25` finds a trial by its sponsor's protocol number. Filterable. Searched with `secondary_ids.search`.

### `doi`
*String.* A DOI for the trial's registry record: the primary registration's, or else the earliest registration's that has one (of the eight registries, only ISRCTN gives DOIs), so `null` for most trials today. Also in [`ids`](#ids) as `doi`. Filterable.

### `registration_number`
*String.* The primary registration's number, e.g. `NCT01131676`: the number to cite the trial by, as a [work](/data/works/attributes/#doi) is cited by its DOI. Every other number the trial has is in [`ids`](#ids). Filterable. Matched by `search=`.

### `display_name`
*String.* The trial's public title, as its primary registration gives it (ClinicalTrials.gov's brief title), e.g. `Randomised Evaluation of COVID-19 Therapy`. See [Common attributes](/data/common-attributes/#display_name). Sortable. Matched by `search=`.

### `scientific_title`
*String.* The full technical title (ClinicalTrials.gov's official title), which often names the design, the drug and its doses. Matched by `search=`.

### `acronym`
*String.* The trial's short name, e.g. `RECOVERY`, when the registry gives one. Papers and the press often name a trial only by its acronym. `null` when the registry has none. Filterable. Matched by `search=`.

### `alternate_titles`
*List of strings.* Other titles for the trial: other registries' titles, and titles in other languages. Matched by `search=`.

### `primary_registration`
*Object.* The registration that leads: it supplies the trial's top-level title, status, dates, enrollment, design and lists (see [One trial, every registry record](#one-trial-every-registry-record)). The same shape as each entry in [`registrations`](#registrations). Returned only: not filterable, sortable or groupable.

### `registrations`
*List.* Every registry record OpenAlex holds for this trial, the way a [work](/data/works/attributes/#locations) lists its `locations`. Each registration keeps its registry's own values, so when two registries disagree you see both: Filter on `registrations.registration_number`, `registrations.doi`, `registrations.license`, `registrations.source.id` and `registrations.status.id`; group by `registrations.license`, `registrations.source.id` and `registrations.status.id`.

- `id`: the registry's short name and its number, e.g. `nct:NCT01131676`.
- `source`: the registry, as the same dehydrated [source](/data/sources/) a work's location carries (ClinicalTrials.gov is [`S4306506416`](https://api.openalex.org/sources/S4306506416)).
- `registration_number`, `landing_page_url`, `doi`: the number, the registry's page for the trial (for ECLAIRE, which has no page per trial, its open-data record, as JSON), and its DOI if it gives one.
- `display_name`: this registry's title.
- `status` and `raw_status`: its status, in the [trial statuses](/data/trial-statuses/) vocabulary and in the registry's own words.
- `registration_date` and `first_posted_date`: when the registry received the record, and when it first made it public; `null` where the registry prints none.
- `start_date`, `primary_completion_date` and `completion_date`, each with `_precision` and `_is_estimated`: its dates.
- `enrollment`, `enrollment_is_estimated`: its participant count.
- `results_posted_date`: when it posted results.
- `license`: the licence of this registry record's text, as a work location's `license`: `cc-by` for ISRCTN, DRKS and RENIS; `other-oa` for ECLAIRE, HumRes, Health Canada and Taiwan, whose terms let anyone reuse the data but aren't a Creative Commons licence; `null` for ClinicalTrials.gov, which states none. It governs the trial's [full registry text](#has_content), never the CC0 record.
- `last_updated_date`: when the registry last updated the record. This is the registry's own date, so it tells you how current the registry's copy is; [`updated_date`](#updated_date) is when OpenAlex last changed the trial.

A registration exists only for a record OpenAlex has harvested; a number a registry merely cites is in [`secondary_ids`](#secondary_ids).

### `registrations_count`
*Integer.* How many [`registrations`](#registrations) the trial has. Filterable.

### `study_designs`
*List.* The trial's [study designs](/data/study-designs/), the same values works carry: `clinical-trial` for an interventional trial, `randomized-controlled-trial` as well when it is randomized, or `observational-study`. Each object has `id` and `display_name`. Filter on `study_designs.id`; group by `study_designs.id`.

### `phases`
*List of integers.* The trial's phases as numbers, lowest first: `0` (Phase 0, which ClinicalTrials.gov calls "Early Phase 1"), `1`, `2`, `3` or `4`. A combined phase 1/2 trial lists both, `[1, 2]`; sub-phases such as 2a and 2b count as their phase. Every registry's phases map onto these five numbers (the EU's "Phase II and Phase III (Integrated)" is `[2, 3]`, ISRCTN's "Phase III/IV" is `[3, 4]`). Empty when no phase applies, as for observational studies and most trials of devices or behavior, or when the registry doesn't state one. `phases:3` finds phase 3 trials; `phases:2|3` finds trials in phase 2 or 3. Filterable and groupable.

### `masking`
*Integer.* The masking (blinding) level the primary registration reports, as a number: how many of the participants, the people giving care, the investigators and the people assessing outcomes are kept from knowing who gets what. `0` is open label, `1` single-blind, `2` double-blind, `3` triple and `4` quadruple, as ClinicalTrials.gov counts them. It is the registry's own statement, not a score OpenAlex computes, and registries count different parties, so compare levels within one registry; to find blinded trials across registries, use [`is_masked`](#is_masked). A registry that says only "blinded" gives `null` here. `null` when the registry doesn't say. `masking:2-4` finds trials blinded at least twice over. Filterable and groupable.

### `is_masked`
*Boolean.* `true` when the registry reports any blinding, either a level above `0` or just "blinded" with no count; `false` for open label; `null` when the registry doesn't say. This is the blinding filter that works across registries: `is_masked:true`. Filterable and groupable.

### `status`
*Object.* Where the trial stands, as its primary registration reports its overall status, in the [trial statuses](/data/trial-statuses/) vocabulary: `not-yet-recruiting`, `recruiting`, `enrolling-by-invitation`, `active-not-recruiting`, `suspended`, `terminated`, `completed` or `withdrawn`. `null` when the registry doesn't tell us where the trial stands now, or when a national registry leads that gives only the trial's status in its own country (see [One trial, every registry record](#one-trial-every-registry-record)). Most often its last word is out of date: the trial hadn't ended, its completion date has passed, and its registry record has gone two years without an update. What it last said is then in [`last_known_status`](#last_known_status), so a stale "recruiting" never counts as recruiting. The other cases are in [When a trial has no status](/data/trial-statuses/#when-a-trial-has-no-status). Filter on `status.id`; group by `status.id`.

### `last_known_status`
*Object.* The last status the registry stated, in the same vocabulary. Equal to [`status`](#status) when that is known, and the only status there is when the registry's word is out of date. Both are `null` when the registry states no status, withholds the record, uses a word that fits none of the [trial statuses](/data/trial-statuses/) or more than one, or prints a "Completed" that [nobody confirmed](/data/trial-statuses/#when-a-trial-has-no-status); its own words are in `raw_status` on the [registration](#registrations). Filter on `last_known_status.id`; group by `last_known_status.id`.

### `status_verified_date`
*String.* When the registrant last confirmed the status, as an [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) date (ClinicalTrials.gov gives the month, so the day is the first). Filterable and sortable.

### `status_verified_date_precision`
*String.* How precise [`status_verified_date`](#status_verified_date) is: `day`, `month` or `year`. Returned only: not filterable, sortable or groupable.

### `registration_date`
*String.* The first day any registry received the trial, as an ISO 8601 date. With [`start_date`](#start_date) it says whether the trial was registered before it began. `null` when none of the trial's registries gives a registration date OpenAlex may use: HumRes, ECLAIRE, Health Canada and Taiwan print none, and RENIS's open file leaves it out, so a trial that only they hold has none. Filterable and sortable.

### `registration_year`
*Integer.* The year of [`registration_date`](#registration_date); `null` when it is. Filterable, sortable and groupable.

### `start_date`
*String.* When the first participant enrolled, or is planned to (see [`start_date_is_estimated`](#start_date_is_estimated)), as an ISO 8601 date. Registries often give only a month: the date is padded to the first day and [`start_date_precision`](#start_date_precision) says so. Filterable and sortable.

### `start_date_precision`
*String.* How precise [`start_date`](#start_date) is: `day`, `month` or `year`. Returned only: not filterable, sortable or groupable.

### `start_date_is_estimated`
*Boolean.* `true` when [`start_date`](#start_date) is a plan, `false` when it is what happened. `null` when the registry doesn't say, as on many older records. Filterable.

### `start_year`
*Integer.* The year of [`start_date`](#start_date). Filterable, sortable and groupable.

### `primary_completion_date`
*String.* When the last participant was examined for the primary outcome, or is planned to be, as an ISO 8601 date. Deadlines for reporting results usually run from this date. Filterable and sortable.

### `primary_completion_date_precision`
*String.* How precise [`primary_completion_date`](#primary_completion_date) is: `day`, `month` or `year`. Returned only: not filterable, sortable or groupable.

### `primary_completion_date_is_estimated`
*Boolean.* `true` when [`primary_completion_date`](#primary_completion_date) is a plan; `null` when the registry doesn't say. Filterable.

### `primary_completion_year`
*Integer.* The year of [`primary_completion_date`](#primary_completion_date). Filterable, sortable and groupable.

### `completion_date`
*String.* When the trial ended, or is planned to, as an ISO 8601 date: the last participant's last visit. Filterable and sortable.

### `completion_date_precision`
*String.* How precise [`completion_date`](#completion_date) is: `day`, `month` or `year`. Returned only: not filterable, sortable or groupable.

### `completion_date_is_estimated`
*Boolean.* `true` when [`completion_date`](#completion_date) is a plan; `null` when the registry doesn't say. Filterable.

### `completion_year`
*Integer.* The year of [`completion_date`](#completion_date). Filterable, sortable and groupable.

### `results_posted_date`
*String.* The first day results were posted to any of the trial's registries, as an ISO 8601 date; `null` when none has posted results. Posting results to a registry is separate from publishing them in a paper: for papers, see [`results_works`](#results_works). The `has_posted_results` filter picks out trials with a date here. Filterable and sortable.

### `results_posted_year`
*Integer.* The year of [`results_posted_date`](#results_posted_date). Filterable, sortable and groupable.

### `enrollment`
*Integer.* How many participants the primary registration reports: the actual count, or the target while [`enrollment_is_estimated`](#enrollment_is_estimated) is `true`. Never mixed in from another registry: a different count from another registration stays on that [registration](#registrations). `null` when a national registry leads and counts only its own country's participants. Filterable and sortable.

### `enrollment_is_estimated`
*Boolean.* `true` when [`enrollment`](#enrollment) is a target, `false` when it is the actual count; `null` when the registry doesn't say. Filterable.

### `sponsors`
*List.* The organizations responsible for the trial: the lead sponsor first, then the collaborators the registry names as helping run or pay for it, each `{institution, raw_institution_name, is_lead}`. `institution` is our dehydrated [institution](/data/institutions/) (`id`, `display_name`, `ror`, `country_code`, `type`, `lineage`) and `raw_institution_name` the name as the registry printed it, the way a work's [location](/data/locations/) pairs its `source` with a `raw_source_name`. `is_lead` is `true` for the lead sponsor the registry names, the organization legally responsible for the trial, as an [authorship](/data/authorships/) marks its corresponding author; it is `null` on every sponsor when a registry lists several and doesn't say which leads (as ISRCTN often does), never guessed from the order; there is no separate lead-sponsor field, as works have no first-author field. `institution.id` is `null` until the name is matched to an institution (see [Sponsors, sites and investigators](#sponsors-sites-and-investigators)). Even before a match, `institution.type` is filled where the registry says what kind of organization the sponsor is. When the sponsor is a person, `institution` is `null` and the name stays in `raw_institution_name`. A sponsor is not necessarily a [funder](#funders). Filter on `sponsors.institution.id`, `sponsors.institution.ror`, `sponsors.institution.country_code`, `sponsors.institution.type`, `sponsors.institution.lineage` and `sponsors.is_lead`; group by `sponsors.institution.id`, `sponsors.institution.country_code` and `sponsors.institution.type`.

Three filters look at the lead sponsor alone: `lead_sponsor.lineage:I…` finds the trials led by an institution or any of its parts, `lead_sponsor.id:I…` only those led under that one record, and `lead_sponsor.type:company` finds industry-led trials; all three also group. For an organization with parts, use the lineage: the US National Institutes of Health leads about 11,000 trials that way and 15 by its own ID, because its institutes are named as the sponsors. `sponsors.institution.lineage` and `sponsors.institution.id` do the same for any sponsor role, lead or collaborator. Search the printed names with `sponsors.raw_institution_name.search`.

### `investigators`
*List.* The people who run the trial, each in the shape of a work's [authorship](/data/authorships/): `author` (an [author](/data/authors/) object, with `id` `null` when no profile was matched; its `display_name` drops titles and credentials, so "Professor Dr. med. Ulrich Pecks" shows as "Ulrich Pecks", while `raw_author_name` keeps the registry's text), `institutions`, `countries`, `contributor_roles`, `raw_author_name`, `raw_orcid`, `raw_affiliation_strings` and `affiliations`. `raw_orcid` is the ORCID the registry prints, as on a work's authorship (ISRCTN gives them; ClinicalTrials.gov doesn't). The investigator a registry names as responsible for the trial is listed as `principal-investigator` when no other official names them. Their roles come from [contributor roles](/data/contributor-roles/): `principal-investigator`, `study-chair`, `study-director`, `sub-investigator` and `scientific-contact`. There is no `author_position` (a registry's order means nothing; the roles say who leads) and no `is_corresponding`. Running a trial doesn't add to an author's [`works_count`](/data/authors/#works_count). Filters on two fields of `investigators` match only when one investigator has both: `investigators.author.id:A…,investigators.contributor_roles.id:principal-investigator` finds trials that author led. Lists of trials show the first 100; a single trial has them all. Filter on `investigators.author.id`, `investigators.author.orcid`, `investigators.institutions.id`, `investigators.institutions.ror`, `investigators.institutions.country_code`, `investigators.institutions.type`, `investigators.institutions.lineage`, `investigators.countries` and `investigators.contributor_roles.id`; group by `investigators.institutions.id`, `investigators.institutions.country_code`, `investigators.institutions.type` and `investigators.contributor_roles.id`.

### `investigators_count`
*Integer.* How many [`investigators`](#investigators) the trial lists. Filterable and sortable.

### `sites`
*List.* Where participants are recruited, each `{institution, raw_institution_name, city, country_code}`, the institution in the [`sponsors`](#sponsors) shape (`null` when the registry names a city but no facility). Many company-run trials name sites only by a code ("Boehringer Ingelheim Investigational Site 1245.25.10043"); those stay unmatched. In a list of trials each trial shows at most its first 100 sites; the single trial and the filters have them all, and [`sites_count`](#sites_count) always says how many there are. Filter on `sites.institution.id`, `sites.institution.ror`, `sites.institution.country_code`, `sites.institution.type`, `sites.institution.lineage` and `sites.country_code`; group by `sites.institution.id`, `sites.institution.country_code`, `sites.institution.type` and `sites.country_code`.

### `sites_count`
*Integer.* How many [`sites`](#sites) the trial lists (615 for EMPA-REG OUTCOME). Filterable and sortable.

### `countries`
*List of strings.* The countries where the trial recruits, as [ISO 3166-1](https://en.wikipedia.org/wiki/ISO_3166-1_alpha-2) codes, from the registries and the sites together. Countries the registry lists as removed are left out. A trial that lists no sites shows only the countries its registries name, which can be fewer: about 6,400 trials have countries and no sites, and a ClinicalTrials.gov trial joined by a Health Canada record can show only Canada. Filterable and groupable.

### `countries_distinct_count`
*Integer.* How many [`countries`](#countries) the trial has. Filterable and sortable.

### `institutions`
*List.* Every [institution](/data/institutions/) the trial is linked to, once each, whatever its role: sponsor, site or an investigator's institution. Dehydrated institutions (`id`, `display_name`, `ror`, `country_code`, `type`, `lineage`), sponsors first. Only matched institutions appear. The `institutions.id` filter means "in any role", as it means "any author's institution" on works, and `institutions.lineage` adds the institution's parts; to ask for one role, filter on `lead_sponsor.id`, [`sponsors`](#sponsors)`.institution.id`, [`sites`](#sites)`.institution.id` or [`investigators`](#investigators)`.institutions.id`. Filter on `institutions.id`, `institutions.ror`, `institutions.country_code`, `institutions.type` and `institutions.lineage`; group by `institutions.id`, `institutions.country_code` and `institutions.type`.

### `institutions_distinct_count`
*Integer.* How many [`institutions`](#institutions) the trial has. Filterable and sortable.

### `funders`
*List.* Who paid for the trial, as dehydrated [funders](/data/funders/) (`id`, `display_name`, `ror`), the same shape as a work's [`funders`](/data/works/attributes/#funders). They come from three places: the registry's funding field; the grant numbers it lists (the funder of each matched grant in [`awards`](#awards), and the institute an NIH grant number names); and sponsors or collaborators that are themselves public or charity funders, such as NIHR or Cancer Research UK, which registries often list as sponsors because they paid. ClinicalTrials.gov has no funding field, so a trial registered only there can have a funder we don't show. A company, university or hospital that sponsors a trial is in [`sponsors`](#sponsors) but not here, unless a registry names it as a funder. About 15% of trials have at least one funder. Filter on `funders.id` and `funders.ror`; group by `funders.id`.

### `awards`
*List.* The [grants](/data/awards/) that fund the trial, in the same shape as a work's [`awards`](/data/works/attributes/#awards) (`id`, `display_name`, `funder_award_id`, `funder_id`, `funder_display_name`). They come from grant numbers the registry lists (ClinicalTrials.gov's secondary IDs of type NIH or other grant), matched to awards OpenAlex holds. Filter on `awards.id`; group by `awards.id`.

### `conditions`
*List of strings.* The conditions or diseases studied, as registered, e.g. `Diabetes Mellitus, Type 2`. Coded versions are in [`conditions_mesh`](#conditions_mesh). Search them with the `conditions.search` filter. Matched by `search=`.

### `conditions_mesh`
*List.* [MeSH](https://www.nlm.nih.gov/mesh/meshhome.html) terms for the trial's conditions alone, from ClinicalTrials.gov's own mapping, in the shape of a work's [`mesh`](/data/works/attributes/#mesh), so trials can be counted by disease: `group_by=conditions_mesh.descriptor_ui`. [`mesh`](#mesh) holds the condition and the intervention terms together. `qualifier_ui`, `qualifier_name` and `is_major_topic` are always `null`. Empty for registries that give no MeSH, such as ISRCTN. Filter on `conditions_mesh.descriptor_ui`; group by `conditions_mesh.descriptor_ui`.

### `mesh`
*List.* [MeSH](https://www.nlm.nih.gov/mesh/meshhome.html) terms for the trial's conditions and interventions, from ClinicalTrials.gov's own mapping, in the same shape as a work's [`mesh`](/data/works/attributes/#mesh). Drugs are often MeSH supplementary concepts (`descriptor_ui` starting with `C`, e.g. `C570240` empagliflozin), not only descriptors (`D…`). `qualifier_ui`, `qualifier_name` and `is_major_topic` are always `null` on trials. Filter on `mesh.descriptor_ui`; group by `mesh.descriptor_ui`.

### `interventions`
*List.* What the trial tests, each `{display_name, type, other_names}`: the name as registered, its [intervention type](/data/intervention-types/) (`drug`, `device`, `biological`, `procedure`, `radiation`, `behavioral`, `genetic`, `dietary-supplement`, `combination-product`, `diagnostic-test` or `other`), and the other names the registry lists (brand names, codes). The type is the registry's own, never inferred: `null` when it states none or a mix. `interventions.type.id:null` finds the trials where no intervention has a type, including trials that list no intervention. ISRCTN states one type for the whole trial, so its trials have one entry, with that type and sometimes no name. Search the names with the `interventions.search` filter. Filter on `interventions.type.id`; group by `interventions.type.id`. Matched by `search=`.

### `arms`
*List.* The trial's arms, the groups participants are assigned to, each `{label, intervention_names}`: the arm's name as registered (e.g. `Placebo`, `Empagliflozin 10 mg`), and the [`interventions`](#interventions) that arm receives. What kind of arm each is (experimental, placebo comparator and so on) is in the trial's [full registry text](#has_content). Returned only: not filterable, sortable or groupable.

### `primary_outcomes`
*List.* What the trial measures to answer its main question, each `{measure, time_frame}`: the outcome's name as registered and when it is measured. Search outcome names with the `outcomes.search` filter, which covers all three outcome lists. OpenAlex reads outcomes from ClinicalTrials.gov only. ISRCTN, for one, licenses its outcome measures under CC BY, not CC0. So a trial whose [primary registration](#primary_registration) is in another registry shows an empty list here and a `null` [`primary_outcomes_count`](#primary_outcomes_count), even when the registry lists its outcomes. Lists of trials show the first 100; a single trial has them all. Matched by `search=`.

### `primary_outcomes_count`
*Integer.* How many [`primary_outcomes`](#primary_outcomes) the trial lists. `null`, not `0`, when the trial's primary registration isn't ClinicalTrials.gov's, because OpenAlex doesn't read other registries' outcomes: `primary_outcomes_count:null` finds those trials, and `primary_outcomes_count:>0` finds the trials that list one. Filterable.

### `secondary_outcomes`
*List.* The other outcomes the trial measures, in the [`primary_outcomes`](#primary_outcomes) shape. Lists of trials show the first 100; a single trial has them all. Matched by `search=`.

### `secondary_outcomes_count`
*Integer.* How many [`secondary_outcomes`](#secondary_outcomes) the trial lists. `null` when [`primary_outcomes_count`](#primary_outcomes_count) is. Filterable.

### `other_outcomes`
*List.* Outcomes the registry lists as neither primary nor secondary, in the [`primary_outcomes`](#primary_outcomes) shape. Lists of trials show the first 100; a single trial has them all. Matched by `search=`.

### `other_outcomes_count`
*Integer.* How many [`other_outcomes`](#other_outcomes) the trial lists. `null` when [`primary_outcomes_count`](#primary_outcomes_count) is. Filterable.

### `eligibility`
*Object.* Who can take part, as facts: `accepts_female`, `accepts_male` and `accepts_healthy_volunteers`; `accepts_children` (under 18), `accepts_adults` (18 to 64) and `accepts_older_adults` (65 and over), the age groups ClinicalTrials.gov uses; `minimum_age_years` and `maximum_age_years` (numbers, in years, so 6 months is `0.5`; `null` means the registry states no limit); and `raw_minimum_age` and `raw_maximum_age` as the registry wrote them (`18 Years`). `eligibility` is `null` when the registry gives none. The registrant's own eligibility criteria text is not included (see [Facts only](#facts-only-cc0)). `eligibility.accepts_children:true` finds trials children can join. Filter on `eligibility.accepts_female`, `eligibility.accepts_male`, `eligibility.accepts_children`, `eligibility.accepts_adults`, `eligibility.accepts_older_adults`, `eligibility.minimum_age_years`, `eligibility.maximum_age_years` and `eligibility.accepts_healthy_volunteers`.

### `results_works`
*List.* OpenAlex IDs of the [works](/data/works/) that report the trial's results: its main results paper, and secondary, follow-up or pooled analyses of its participants. See [Links to works](#links-to-works). Filterable.

### `results_works_count`
*Integer.* How many [`results_works`](#results_works) the trial has. `0` means no linked results paper was found in the sources OpenAlex covers, not that none was published. Filterable and sortable.

### `referenced_works`
*List.* OpenAlex IDs of the works the trial's registry records cite as background reading, as a work's [`referenced_works`](/data/works/attributes/#referenced_works) lists the works it cites. The `cites` filter is an alias: `cites:W…` finds the trials that cite a work. Filterable.

### `referenced_works_count`
*Integer.* How many [`referenced_works`](#referenced_works) the trial has. Filterable and sortable.

### `cited_by_count`
*Integer.* How many works are linked to the trial: those that name it by its registry number, and those that report its results. Each counts once. As on [works](/data/works/attributes/#cited_by_count). Filterable and sortable.

### `counts_by_year`
*List.* For each year, `{year, results_works_count, cited_by_count}`: how many of the trial's results works, and how many of the works counted in [`cited_by_count`](#cited_by_count), were published that year, newest year first. The years' `cited_by_count` add up to the trial's. Years with no linked works are left out. Returned only: not filterable, sortable or groupable.

### `primary_topic`
*Object.* The trial's top-ranked [topic](/data/topics/), with its `subfield`, `field` and `domain`, in the same shape as a [work's](/data/works/attributes/#primary_topic). The first entry in [`topics`](#topics). It comes from the same classifier that [assigns topics to works](/data/topics/#assigning-topics-to-works), which reads the trial's titles, conditions, interventions and primary outcomes, so trials and papers can be counted by the same topics. For the disease or the drug itself, use [`conditions_mesh`](#conditions_mesh) or [`mesh`](#mesh), which come from the registry. `null` when the trial's text is too short to classify, or for up to a week when the trial is new. Filter on `primary_topic.id`, `primary_topic.subfield.id`, `primary_topic.field.id` and `primary_topic.domain.id`; group by `primary_topic.id`, `primary_topic.subfield.id`, `primary_topic.field.id` and `primary_topic.domain.id`.

### `topics`
*List.* Up to three ranked [topics](/data/topics/) for the trial, each with a `score` and its subfield, field and domain. Filter on `topics.id`, `topics.subfield.id`, `topics.field.id` and `topics.domain.id`; group by `topics.id`, `topics.subfield.id`, `topics.field.id` and `topics.domain.id`.

### `keywords`
*List.* [Keywords](/data/keywords/) for the trial, as on works, from the same model, each with a `score`. Filter on `keywords.id`; group by `keywords.id`.

### `sustainable_development_goals`
*List.* The UN [Sustainable Development Goals](/data/sdgs/) the trial bears on, as on works. Nearly every trial has goal 3, good health and well-being, so filtering on it narrows little. Filter on `sustainable_development_goals.id`; group by `sustainable_development_goals.id`.

### `has_content`
*Object.* Whether OpenAlex holds the trial's full registry text as a separate document, as a work's [`has_content`](/data/works/attributes/#has_content) says whether it holds a PDF: `{"markdown": true}` when it does. The document is the primary registration's whole record, prose included (summaries, descriptions, eligibility criteria, arm descriptions, the reason a trial stopped), as Markdown under its registration's [`license`](#registrations), so it is never part of the CC0 record (see [Facts only](#facts-only-cc0)). Returned only: not filterable, sortable or groupable. Not filled yet: no trial has this field until content.openalex.org serves trial documents. Until then the API refuses filters and group_by on it, with a message, rather than answer 0.

### `content_urls`
*Object.* Where to download the trial's full registry text: `{"markdown": "https://content.openalex.org/clinical-trials/R1000112421.md"}`, as a work's [`content_urls`](/data/works/attributes/#content_urls) gives its PDF. `null` until the document exists. Not filled yet: no trial has this field until content.openalex.org serves trial documents.

### `created_date`
*String.* When this trial was added to OpenAlex. See [Common attributes](/data/common-attributes/#created_date). Filterable and sortable.

### `updated_date`
*String.* When anything in this trial last changed in OpenAlex: the date we processed the registry's latest record into it. It moves only when the record's content changes. For when the registry itself last updated its record, see each registration's `last_updated_date` in [`registrations`](#registrations). See [Common attributes](/data/common-attributes/#updated_date). Filterable and sortable.

## In the API

The Clinical trials endpoint is at [`api.openalex.org/clinical-trials`](https://api.openalex.org/clinical-trials). Fetch one trial by its ID, [`/clinical-trials/R1000112421`](https://api.openalex.org/clinical-trials/R1000112421), or by a registry number, [`/clinical-trials/nct:NCT01131676`](https://api.openalex.org/clinical-trials/nct:NCT01131676); or list them and [filter](/api/filtering/), [search](/api/searching/), [sort](/api/sorting/), [group](/api/grouping/), [sample](/api/paging/) and [page](/api/paging/) over the fields above. [Autocomplete](/api/autocomplete/) at `/autocomplete/clinical-trials?q=` matches titles, acronyms and registry numbers. Two vocabularies have their own endpoints: [`/trial-statuses`](/data/trial-statuses/) and [`/intervention-types`](/data/intervention-types/). Phases and masking are numbers, so they need none.

```
# A trial by its ClinicalTrials.gov number
https://api.openalex.org/clinical-trials/nct:NCT04381936

# Industry-led phase 3 trials, by status
https://api.openalex.org/clinical-trials?filter=lead_sponsor.type:company,phases:3&group_by=status.id

# Recruiting trials of a condition
https://api.openalex.org/clinical-trials?filter=status.id:recruiting,conditions.search:glioblastoma

# The papers that report a trial's results
https://api.openalex.org/clinical-trials/nct:NCT01131676?select=results_works

# The trials that list a work as background reading
https://api.openalex.org/clinical-trials?filter=cites:W2071382252
```

**Sort.** With a search, trials come in order of relevance. Otherwise they come by [`cited_by_count`](#cited_by_count), most first, then newest [`registration_date`](#registration_date) first, then ID; `sort=` changes it, as on works.

**Values with spaces.** As everywhere in the API, a space in a filter value means AND, so put double quotes around a value that holds one: `clinical-trials?filter=acronym:"CLEAR Outcomes"` (see [Spaces inside a value](/api/filtering/#spaces-inside-a-value)).

**Search.** `search=` matches titles, the acronym, conditions, interventions and outcome measures. To search one of them, use `display_name.search`, `conditions.search`, `interventions.search` or `outcomes.search`.

**Filters within one list entry.** Filters on two fields of the same list (`investigators.author.id` with `investigators.contributor_roles.id`) match only when one entry has both.

**Works-style names.** These filters carry over from works: `author.id` and `author.orcid` (the same as `investigators.author.id` and `investigators.author.orcid`), `institutions.id` (any role), `cites:W…` (the same as `referenced_works`) and `has_doi`.

**The lead sponsor.** `lead_sponsor.lineage`, `lead_sponsor.id` and `lead_sponsor.type` filter and group on the sponsor marked `is_lead`, never a collaborator: `lead_sponsor.lineage:I1299303238` lists the trials led by the US National Institutes of Health or one of its institutes, and `sponsors.institution.lineage:I1299303238` adds those they help run.

**Dates.** The registration, start, completion and results dates take `from_` and `to_` filters, e.g. `from_start_date:2020-01-01`, and each year takes ranges, `start_year:2015-2020`. `from_created_date`, `to_created_date`, `from_updated_date` and `to_updated_date` work as on works, [on plans that include them](/api/filtering/).

### Filter, sort and group_by fields

Every field a trial can be filtered, sorted or grouped on. Values are matched as on works: IDs short or long, `|` for OR, `!` for NOT, `<` and `>` on numbers and dates.

| Field | Filter | Sort | Group by | Notes |
|---|---|---|---|---|
| `id` | yes |  |  |  |
| `doi` | yes |  |  |  |
| `registration_number` | yes |  |  |  |
| `display_name` |  | yes |  |  |
| `acronym` | yes |  |  |  |
| `registration_year` | yes | yes | yes |  |
| `registration_date` | yes | yes |  | also `from_` and `to_` |
| `ids.<registry>` | yes |  |  | the eight registries OpenAlex holds; any other key is refused (its numbers are in `secondary_ids`) |
| `secondary_ids` | yes |  |  |  |
| `study_designs.id` | yes |  | yes |  |
| `phases` | yes |  | yes |  |
| `masking` | yes |  | yes |  |
| `is_masked` | yes |  | yes |  |
| `status.id` | yes |  | yes |  |
| `last_known_status.id` | yes |  | yes |  |
| `status_verified_date` | yes | yes |  | also `from_` and `to_` |
| `start_year` | yes | yes | yes |  |
| `start_date` | yes | yes |  | also `from_` and `to_` |
| `start_date_is_estimated` | yes |  |  |  |
| `primary_completion_year` | yes | yes | yes |  |
| `primary_completion_date` | yes | yes |  | also `from_` and `to_` |
| `primary_completion_date_is_estimated` | yes |  |  |  |
| `completion_year` | yes | yes | yes |  |
| `completion_date` | yes | yes |  | also `from_` and `to_` |
| `completion_date_is_estimated` | yes |  |  |  |
| `results_posted_year` | yes | yes | yes |  |
| `results_posted_date` | yes | yes |  | also `from_` and `to_` |
| `enrollment` | yes | yes |  |  |
| `enrollment_is_estimated` | yes |  |  |  |
| `investigators_count` | yes | yes |  |  |
| `investigators.author.id` | yes |  |  |  |
| `investigators.author.orcid` | yes |  |  |  |
| `investigators.institutions.id` | yes |  | yes |  |
| `investigators.institutions.ror` | yes |  |  |  |
| `investigators.institutions.country_code` | yes |  | yes |  |
| `investigators.institutions.type` | yes |  | yes |  |
| `investigators.institutions.lineage` | yes |  |  |  |
| `investigators.countries` | yes |  |  |  |
| `investigators.contributor_roles.id` | yes |  | yes |  |
| `sponsors.institution.id` | yes |  | yes |  |
| `sponsors.institution.ror` | yes |  |  |  |
| `sponsors.institution.country_code` | yes |  | yes |  |
| `sponsors.institution.type` | yes |  | yes |  |
| `sponsors.institution.lineage` | yes |  |  |  |
| `sponsors.is_lead` | yes |  |  |  |
| `sites_count` | yes | yes |  |  |
| `sites.institution.id` | yes |  | yes |  |
| `sites.institution.ror` | yes |  |  |  |
| `sites.institution.country_code` | yes |  | yes |  |
| `sites.institution.type` | yes |  | yes |  |
| `sites.institution.lineage` | yes |  |  |  |
| `sites.country_code` | yes |  | yes |  |
| `institutions.id` | yes |  | yes |  |
| `institutions.ror` | yes |  |  |  |
| `institutions.country_code` | yes |  | yes |  |
| `institutions.type` | yes |  | yes |  |
| `institutions.lineage` | yes |  |  |  |
| `countries` | yes |  | yes |  |
| `countries_distinct_count` | yes | yes |  |  |
| `institutions_distinct_count` | yes | yes |  |  |
| `conditions_mesh.descriptor_ui` | yes |  | yes |  |
| `interventions.type.id` | yes |  | yes |  |
| `primary_outcomes_count` | yes |  |  |  |
| `secondary_outcomes_count` | yes |  |  |  |
| `other_outcomes_count` | yes |  |  |  |
| `eligibility.accepts_female` | yes |  |  |  |
| `eligibility.accepts_male` | yes |  |  |  |
| `eligibility.accepts_children` | yes |  |  |  |
| `eligibility.accepts_adults` | yes |  |  |  |
| `eligibility.accepts_older_adults` | yes |  |  |  |
| `eligibility.minimum_age_years` | yes |  |  |  |
| `eligibility.maximum_age_years` | yes |  |  |  |
| `eligibility.accepts_healthy_volunteers` | yes |  |  |  |
| `cited_by_count` | yes | yes |  |  |
| `primary_topic.id` | yes |  | yes |  |
| `primary_topic.subfield.id` | yes |  | yes |  |
| `primary_topic.field.id` | yes |  | yes |  |
| `primary_topic.domain.id` | yes |  | yes |  |
| `topics.id` | yes |  | yes |  |
| `topics.subfield.id` | yes |  | yes |  |
| `topics.field.id` | yes |  | yes |  |
| `topics.domain.id` | yes |  | yes |  |
| `keywords.id` | yes |  | yes |  |
| `mesh.descriptor_ui` | yes |  | yes |  |
| `registrations_count` | yes |  |  |  |
| `registrations.registration_number` | yes |  |  |  |
| `registrations.doi` | yes |  |  |  |
| `registrations.license` | yes |  | yes |  |
| `registrations.source.id` | yes |  | yes |  |
| `registrations.status.id` | yes |  | yes |  |
| `sustainable_development_goals.id` | yes |  | yes |  |
| `awards.id` | yes |  | yes |  |
| `funders.id` | yes |  | yes |  |
| `funders.ror` | yes |  |  |  |
| `results_works_count` | yes | yes |  |  |
| `results_works` | yes |  |  |  |
| `referenced_works_count` | yes | yes |  |  |
| `referenced_works` | yes |  |  |  |
| `updated_date` | yes | yes |  | also `from_` and `to_` |
| `created_date` | yes | yes |  | also `from_` and `to_` |
| `has_posted_results` | yes |  | yes | `true` when a registry has posted results |
| `has_doi` | yes |  |  | `true` when the trial has a `doi` |
| `lead_sponsor.id` | yes |  | yes | the sponsor with `is_lead`: its institution id |
| `lead_sponsor.lineage` | yes |  | yes | the sponsor with `is_lead`: its institution or any that one belongs to |
| `lead_sponsor.type` | yes |  | yes | the sponsor with `is_lead`: its institution type |

For every endpoint see the [endpoints index](/api/endpoints/).
