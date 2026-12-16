---
title: "Trial statuses"
updated: 2026-12-16
description: "Where a clinical trial stands: not yet recruiting, recruiting, enrolling by invitation, active but not recruiting, suspended, terminated, completed or withdrawn. What each means, why the list is ClinicalTrials.gov's, when a trial has no status, and how the words of WHO, HL7 FHIR and trial registries map to it."
tags: ["reference"]
entity:
  example: "trial-statuses/recruiting"
  api: "trial-statuses"
  linksTo:
    - "clinical-trials"
---
A **trial status** says where a [clinical trial](/data/clinical-trials/) stands: still to start, recruiting participants, running with the participants it has, stopped, or finished. There are eight, [ClinicalTrials.gov's own](#where-the-list-comes-from), and other registries' words [map to them](#crosswalk). Use them to find trials that say they are recruiting, or to count how many trials in a field stopped early. A status's OpenAlex ID looks like `https://openalex.org/trial-statuses/recruiting`; list all eight at [`api.openalex.org/trial-statuses`](https://api.openalex.org/trial-statuses).

Trial statuses are a [vocabulary](/data/vocabulary/): OpenAlex records the status the registry states and never guesses one.

## About

### Where the list comes from

The eight are ClinicalTrials.gov's [Overall Recruitment Status](https://clinicaltrials.gov/policy/protocol-definitions), with its names. The U.S. National Library of Medicine maintains the list, and the eight haven't changed since 2007. OpenAlex uses it as it stands because others already do: [schema.org](https://schema.org/MedicalStudyStatus) and Wikidata include all eight, HL7's FHIR standard for health records added most of the ones it lacked in 2023, and the trial registries of Germany, Thailand and Pakistan ask for the same eight, some in other words.

The World Health Organization's list for registries is shorter (Pending, Recruiting, Suspended, Complete, Other), and its "Complete" means only that recruiting is over. Two Alzheimer's trials show what that loses. [A trial of aducanumab](https://api.openalex.org/clinical-trials/nct:NCT02477800) was stopped early, so it is `terminated`. [A trial of lecanemab](https://api.openalex.org/clinical-trials/nct:NCT03887455) was full and still following its participants in December 2026, so it was `active-not-recruiting`. On WHO's list both are Complete.

[Why this list, at length](https://github.com/ourresearch/openalex-clinical-trials/blob/main/docs/trial-statuses.md) compares it with WHO's, FHIR's and the EU's on the words of 47 registries.

### When a trial has no status

A trial's [`status`](/data/clinical-trials/#status) is `null` when its registry doesn't tell us where it stands now. There are four cases:

- **The last word is out of date.** The registry last said the trial was still going or yet to start, but its completion date has passed and its record has gone two years without an update. (A trial that has ended keeps its status, however old the record.) ClinicalTrials.gov calls this "Unknown status", and OpenAlex applies the same two-year rule to every other registry that dates its updates. RENIS doesn't, so [its rule](#how-registries-words-become-a-status) counts from the trial's start. What the registry last said is in [`last_known_status`](/data/clinical-trials/#last_known_status). About one trial in six is in this state.
- **The registry doesn't say which status it is.** It prints none, or a word that could mean several. ISRCTN's "Stopped", for example, doesn't say whether anyone had joined the trial. Then `last_known_status` is `null` too.
- **ISRCTN worked out "Completed" from a planned date.** ISRCTN prints Completed once the planned end has passed. If the record was last updated before that end, and the end is now more than two years past, nobody has confirmed it, and both fields are `null`.
- **A national registry leads.** The registries of France, Switzerland, Canada, Taiwan and Argentina describe a trial's part in their own country. When one of them leads, both fields are `null` unless the registry says the status is the whole trial's, as Argentina's records sometimes do. The country's status is on its [registration](/data/clinical-trials/#registrations).

So `status.id:recruiting` leaves out trials whose "recruiting" has gone stale. A record can still be out of date for up to two years before that, so check the registry's page before you tell anyone a trial is open. The registry's own words are always in `raw_status`, on the trial's [registration](/data/clinical-trials/#registrations).

```
# Trials last known to be recruiting, whose record has gone stale
https://api.openalex.org/clinical-trials?filter=status.id:null,last_known_status.id:recruiting
```

### One status per registration

Each of a trial's [registrations](/data/clinical-trials/#registrations) keeps its own registry's status, mapped to these values. The trial's top-level status is its primary registration's, unless that is a national registry's [status for one country](#when-a-trial-has-no-status).

### How registries' words become a status

This is what OpenAlex does with each word its registries print. A registry that prints a word not listed here gets a `null` status until the word is added.

| Registry | Its words, and the status each one becomes | Words that become no single status |
|---|---|---|
| [ClinicalTrials.gov](https://clinicaltrials.gov/api/v2/studies/enums) | `NOT_YET_RECRUITING` → `not-yet-recruiting`<br>`RECRUITING` → `recruiting`<br>`ENROLLING_BY_INVITATION` → `enrolling-by-invitation`<br>`ACTIVE_NOT_RECRUITING` → `active-not-recruiting`<br>`COMPLETED` → `completed`<br>`SUSPENDED` → `suspended`<br>`TERMINATED` → `terminated`<br>`WITHDRAWN` → `withdrawn` | `UNKNOWN`: what it said before is in `last_known_status`<br>`WITHHELD`: the registry withholds the record |
| [ISRCTN](https://www.isrctn.com/api/query/format/default?q=ISRCTN50189673) | Completed → `completed`<br>Recruiting → `recruiting`<br>No longer recruiting → `active-not-recruiting`<br>Not yet recruiting → `not-yet-recruiting`<br>Suspended → `suspended`<br>Enrolling by Invitation → `enrolling-by-invitation`<br>Stopped, when the record counts at least one participant → `terminated` | Completed, when [worked out from a planned date nobody confirmed](#when-a-trial-has-no-status)<br><br>Stopped, when it counts none: ISRCTN prints 0 until a count is reported |
| [German Clinical Trials Register (DRKS)](https://drks.de/search/en) | Recruiting planned → `not-yet-recruiting`<br>Recruiting ongoing → `recruiting`<br>Enrolling by invitation → `enrolling-by-invitation`<br>Recruiting suspended on temporary hold → `suspended`<br>Recruiting complete, study continuing → `active-not-recruiting`<br>Recruiting complete, study complete → `completed`<br>Recruiting stopped (after recruiting started) → `terminated`<br>Recruiting withdrawn (before recruiting started) → `withdrawn` | – |
| [ECLAIRE (France)](https://eclaire-api.sante.gouv.fr/documentation?filename=doc_technique.pdf) | À démarrer, Recrutement en attente → `not-yet-recruiting`<br>En cours, Recrutement ouvert → `recruiting`<br>En cours, Recrutement fermé → `active-not-recruiting`<br>Suspendue, Recrutement fermé; Suspendue, Recrutement en attente → `suspended`<br>Terminée, Recrutement en attente; Terminée, Recrutement fermé; Terminée, Recrutement ouvert; Terminée, Archivée, Recrutement en attente; Terminée, Archivée, Recrutement fermé; Terminée, Archivée, Recrutement ouvert → `completed`<br>Terminée (Fin anticipée), Recrutement en attente; Terminée (Fin anticipée), Recrutement fermé; Terminée (Fin anticipée), Recrutement ouvert; Terminée (Fin anticipée), Archivée, Recrutement en attente; Terminée (Fin anticipée), Archivée, Recrutement ouvert → `terminated` | À démarrer, Recrutement fermé<br>À démarrer, Recrutement ouvert<br>Prorogée, Recrutement en attente<br>Prorogée, Recrutement ouvert<br>En cours, Recrutement en attente<br>Archivée, Recrutement en attente (`completed`, `terminated` or `withdrawn`)<br>Archivée, Recrutement fermé (`completed`, `terminated` or `withdrawn`)<br>Expirée, Recrutement en attente (`terminated` or `withdrawn`)<br>Expirée, Recrutement ouvert (`terminated` or `withdrawn`)<br>Abandonnée, Recrutement en attente (`terminated` or `withdrawn`) |
| [HumRes (Switzerland)](https://www.humanforschung-schweiz.ch/en/trial-search/) | recruitment not started yet → `not-yet-recruiting`<br>recruitment ongoing → `recruiting`<br>recruitment temporarily on hold → `suspended` | recruitment completed (`active-not-recruiting`, `completed` or `terminated`)<br>Unknown |
| [RENIS (Argentina)](https://datos.salud.gob.ar/dataset/registro-nacional-de-investigaciones-en-salud-renis) | Finalizado → `completed`<br>Activo incorporando pacientes → `recruiting`<br>Activo no incorporando → `active-not-recruiting`<br>No iniciado aún → `not-yet-recruiting` | Suspendido (`suspended` or `terminated`)<br><br>Activo incorporando pacientes, for observational studies and studies the health ministry funds, whose registrants are told to pick it whatever the real status<br><br>Activo incorporando pacientes, Activo no incorporando and No iniciado aún, when the trial began more than five years ago: the file has no update date, and most such trials are over |
| [Health Canada's clinical trials database](https://health-products.canada.ca/api/documentation/cta-documentation-en.html) | – | `ONGOING`<br>`CLOSED` (`completed`, `terminated` or `withdrawn`)<br>`PENDING` |

Taiwan FDA states no status, so a trial it leads has none.

## Values

The live list is at [`api.openalex.org/trial-statuses`](https://api.openalex.org/trial-statuses).

| ID | Display name | Definition |
|---|---|---|
| `not-yet-recruiting` | Not yet recruiting | The study has not started recruiting participants. |
| `recruiting` | Recruiting | The study is recruiting participants, whether or not anyone has enrolled yet. |
| `enrolling-by-invitation` | Enrolling by invitation | The study takes only people it invites, from a group the researchers chose in advance. |
| `active-not-recruiting` | Active, not recruiting | The study is under way, with participants being treated or examined, but is not recruiting new ones. |
| `suspended` | Suspended | The study has stopped early but may start again. |
| `terminated` | Terminated | The study stopped early and will not start again. |
| `completed` | Completed | The study ended normally, and participants are no longer being treated or examined. |
| `withdrawn` | Withdrawn | The study stopped before its first participant enrolled. |

## Crosswalk

How the eight compare with other lists, so you can line them up with data you already have. Terms were matched by what each list says they mean, not by the word: "Complete" is the end of recruiting at WHO, and the end of the trial in Japan's registry.

This section compares lists; it isn't what OpenAlex does with a registry's word, which is in [How registries' words become a status](#how-registries-words-become-a-status). A term with nothing after it is an exact match. `close` is similar but not the same, `broad` means their term covers more than ours, `narrow` means it covers less, and `related` means it only bears on ours.

### Standards

ClinicalTrials.gov, schema.org and Wikidata each have an exact match for all eight (schema.org adds two about results). These three lists differ:

| ID | [WHO data set](https://www.who.int/tools/clinical-trials-registry-platform/network/who-data-set) | [HL7 FHIR (R5)](https://hl7.org/fhir/R5/codesystem-research-study-status.html) | NCI Thesaurus |
|---|---|---|---|
| `not-yet-recruiting` | Pending | In Review (narrow)<br>Approved (narrow)<br>Not yet recruiting | [Not Yet Enrolling](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C211610) |
| `recruiting` | Recruiting (close) | Recruiting<br>Active (close) | [Study is Recruiting](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C221713) |
| `enrolling-by-invitation` | Recruiting (broad) | Active (broad)<br>Enrolling by invitation | [Enrolling by Invitation](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C211611) |
| `active-not-recruiting` | Complete (broad) | Active, not recruiting<br>Closed to Accrual (close)<br>Closed to Accrual and Intervention (narrow) | [Study Closed to Accrual](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70751) (close)<br>[Study Closed to Accrual and Treatment](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70752) (narrow) |
| `suspended` | Suspended (close) | Temporarily Closed to Accrual (close)<br>Temporarily Closed to Accrual and Intervention (narrow) | [Study on Hold](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70755) (close) |
| `terminated` | Complete (broad) | Administratively Completed<br>Terminated | [Study Terminated](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70757) |
| `completed` | Complete (broad) | Completed | [Completed Clinical Study](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70756) |
| `withdrawn` | – | Withdrawn (close) | [Study Withdrawn](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70758) (close) |

### Other registries

We read the status words of more than 40 registries, including ones OpenAlex doesn't hold yet. How each word compares is in [a table you can download](https://github.com/ourresearch/openalex-clinical-trials/blob/main/crosswalks/trial-statuses.csv), with [a guide to its columns](https://github.com/ourresearch/openalex-clinical-trials/blob/main/crosswalks/README.md).

## Attributes

The top-level fields on a **trial status** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`display_name`](/data/common-attributes/#display_name), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/).

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this status, e.g. `https://openalex.org/trial-statuses/recruiting`. The last segment is the value you filter on.

### `display_name`
*String.* The status's name, e.g. `Active, not recruiting`.

### `description`
*String.* What the status means, in a sentence (the definitions in [Values](#values)).

### `standard_terms`
*List of objects.* The terms other lists use for this status or something near it, in the shape [link types](/data/link-types/#standard_terms) use. Each object has:

- `vocabulary`: the list's name, e.g. `WHO Trial Registration Data Set`.
- `term`: the term as that list spells it, e.g. `Complete`.
- `url`: where that list is published.
- `match`: how close their term is to ours, as a [SKOS mapping level](https://www.w3.org/TR/skos-reference/#mapping).
  - `exact`: the same status.
  - `close`: similar, but not the same.
  - `broad`: their term also covers more than ours.
  - `narrow`: their term covers only part of ours.
  - `related`: something else that bears on it.

One term can appear under several statuses: WHO's "Complete" is `broad` under `active-not-recruiting`, `completed` and `terminated`, because it covers all three. So `standard_terms` says which outside words are near ours. What OpenAlex does with a registry's word is in [How registries' words become a status](#how-registries-words-become-a-status).

### `clinical_trials_count`
*Integer.* How many [clinical trials](/data/clinical-trials/) have this status. Trials with a `null` status are not counted.

### `created_date`
*String.* When the status was added to OpenAlex. See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* When the record last changed. See [Common attributes](/data/common-attributes/#updated_date).

## In the API

The Trial statuses endpoint is at [`api.openalex.org/trial-statuses`](https://api.openalex.org/trial-statuses). Fetch one by ID, [`/trial-statuses/recruiting`](https://api.openalex.org/trial-statuses/recruiting), or list all eight. Statuses show up on [clinical trials](/data/clinical-trials/) in [`status`](/data/clinical-trials/#status) and [`last_known_status`](/data/clinical-trials/#last_known_status).

```
# All eight statuses
https://api.openalex.org/trial-statuses

# Trials of a condition that are listed as recruiting
https://api.openalex.org/clinical-trials?filter=status.id:recruiting,conditions.search:sickle cell

# How depression trials end: completed, terminated or withdrawn
https://api.openalex.org/clinical-trials?filter=status.id:terminated|completed|withdrawn,conditions.search:depression&group_by=status.id
```
