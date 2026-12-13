---
title: "Trial statuses"
updated: 2026-12-10
description: "Where a clinical trial stands: not yet recruiting, recruiting, enrolling by invitation, active but not recruiting, suspended, terminated, completed or withdrawn. What each means, why the list is ClinicalTrials.gov's, when a trial has no status, and how the words of WHO, HL7 FHIR and more than 40 trial registries map to it."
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

### When a trial has no status

A trial's [`status`](/data/clinical-trials/#status) is `null` when its registry doesn't tell us where it stands now. There are three cases:

- **The last word is out of date.** The registry last said the trial was still going or yet to start, but its completion date has passed and its record has gone two years without an update. (A trial that has ended keeps its status, however old the record.) ClinicalTrials.gov calls this "Unknown status", and OpenAlex applies the same two-year rule to every other registry. What the registry last said is in [`last_known_status`](/data/clinical-trials/#last_known_status). About one trial in six is in this state.
- **The registry doesn't say which status it is.** It prints none, or a word that could mean several. ISRCTN's "Stopped", for example, doesn't say whether anyone had joined the trial. Then `last_known_status` is `null` too.
- **ISRCTN worked out "Completed" from a planned date.** ISRCTN prints Completed once the planned end has passed. If the record was last updated before that end, and the end is now more than two years past, nobody has confirmed it, and both fields are `null`.

So `status.id:recruiting` leaves out trials whose "recruiting" has gone stale. A record can still be out of date for up to two years before that, so check the registry's page before you tell anyone a trial is open. The registry's own words are always in `raw_status`, on the trial's [registration](/data/clinical-trials/#registrations).

```
# Trials last known to be recruiting, whose record has gone stale
https://api.openalex.org/clinical-trials?filter=status.id:null,last_known_status.id:recruiting
```

### One status per registration

Each of a trial's [registrations](/data/clinical-trials/#registrations) keeps its own registry's status, mapped to these values. The trial's top-level status is its primary registration's.

### How registries' words become a status

This is what OpenAlex does with each word its registries print. A registry that prints a word not listed here gets a `null` status until the word is added.

| Registry | Its words, and the status each one becomes | Words that become no single status |
|---|---|---|
| [ClinicalTrials.gov](https://clinicaltrials.gov/api/v2/studies/enums) | `NOT_YET_RECRUITING` → `not-yet-recruiting`<br>`RECRUITING` → `recruiting`<br>`ENROLLING_BY_INVITATION` → `enrolling-by-invitation`<br>`ACTIVE_NOT_RECRUITING` → `active-not-recruiting`<br>`COMPLETED` → `completed`<br>`SUSPENDED` → `suspended`<br>`TERMINATED` → `terminated`<br>`WITHDRAWN` → `withdrawn` | `UNKNOWN`: what it said before is in `last_known_status`<br>`WITHHELD`: the registry withholds the record |
| [ISRCTN](https://www.isrctn.com/page/definitions) | Completed → `completed`<br>Recruiting → `recruiting`<br>No longer recruiting → `active-not-recruiting`<br>Not yet recruiting → `not-yet-recruiting`<br>Suspended → `suspended`<br>Enrolling by Invitation → `enrolling-by-invitation`<br>Stopped, when the record counts at least one participant → `terminated` | Completed, when [worked out from a planned date nobody confirmed](#when-a-trial-has-no-status)<br><br>Stopped, when it counts none: ISRCTN prints 0 until a count is reported |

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

OpenAlex doesn't hold these registries' records. Their words are here so you can line up your own copies. In the API, [`standard_terms`](#standard_terms) has the standards above and, of these registries, only the EU Clinical Trials Information System.

| Registry | Its words, and the status each compares to | Words with no single match |
|---|---|---|
| [German Clinical Trials Register (DRKS)](https://drks.de/search/en) | `not-yet-recruiting`: Recruiting planned<br>`recruiting`: Recruiting ongoing<br>`enrolling-by-invitation`: Enrolling by invitation<br>`suspended`: Recruiting suspended on temporary hold (close)<br>`active-not-recruiting`: Recruiting complete, study continuing<br>`completed`: Recruiting complete, study complete<br>`terminated`: Recruiting stopped (after recruiting started) (close)<br>`withdrawn`: Recruiting withdrawn (before recruiting started) (narrow) | – |
| [ECLAIRE (France)](https://eclaire-api.sante.gouv.fr/documentation?filename=doc_technique.pdf) | `not-yet-recruiting`: À démarrer, Recrutement en attente<br>`recruiting`: En cours, Recrutement ouvert (close)<br>`active-not-recruiting`: En cours, Recrutement fermé<br>`suspended`: Suspendue, Recrutement fermé; Suspendue, Recrutement en attente<br>`completed`: Terminée, Recrutement en attente (close); Terminée, Recrutement fermé (close); Terminée, Recrutement ouvert (close); Terminée, Archivée, Recrutement en attente (close); Terminée, Archivée, Recrutement fermé (close); Terminée, Archivée, Recrutement ouvert (close)<br>`terminated`: Terminée (Fin anticipée), Recrutement en attente; Terminée (Fin anticipée), Recrutement fermé; Terminée (Fin anticipée), Recrutement ouvert; Terminée (Fin anticipée), Archivée, Recrutement en attente; Terminée (Fin anticipée), Archivée, Recrutement ouvert | À démarrer, Recrutement fermé<br>À démarrer, Recrutement ouvert<br>Prorogée, Recrutement en attente<br>Prorogée, Recrutement ouvert<br>En cours, Recrutement en attente<br>Archivée, Recrutement en attente (`completed`, `terminated` or `withdrawn`)<br>Archivée, Recrutement fermé (`completed`, `terminated` or `withdrawn`)<br>Expirée, Recrutement en attente (`terminated` or `withdrawn`)<br>Expirée, Recrutement ouvert (`terminated` or `withdrawn`)<br>Abandonnée, Recrutement en attente (`terminated` or `withdrawn`) |
| [HumRes (Switzerland)](https://www.humanforschung-schweiz.ch/en/trial-search/) | `not-yet-recruiting`: recruitment not started yet<br>`recruiting`: recruitment ongoing (close)<br>`suspended`: recruitment temporarily on hold (close) | recruitment completed (`active-not-recruiting`, `completed` or `terminated`)<br>Unknown |
| [RENIS (Argentina)](https://datos.salud.gob.ar/dataset/registro-nacional-de-investigaciones-en-salud-renis) | `completed`: Finalizado (close)<br>`recruiting`: Activo incorporando pacientes (close)<br>`active-not-recruiting`: Activo no incorporando<br>`not-yet-recruiting`: No iniciado aún | Suspendido (`suspended` or `terminated`) |
| [Health Canada's clinical trials database](https://health-products.canada.ca/api/documentation/cta-documentation-en.html) | – | `ONGOING`<br>`CLOSED` (`completed`, `terminated` or `withdrawn`)<br>`PENDING` |
| [WHO's search portal (ICTRP)](https://trialsearch.who.int/AdvSearch.aspx) | `recruiting`: Recruiting (close) | Not recruiting<br>Authorised<br>Not Available |
| [Chinese Clinical Trial Registry](https://www.chictr.org.cn/recruitmentstatusprojEN.html) | `not-yet-recruiting`: Pending<br>`recruiting`: Recruiting (close)<br>`suspended`: Temporary halt (close) | Completed (`completed` or `terminated`) |
| [International Traditional Medicine Clinical Trial Registry](http://itmctr.ccebtcm.org.cn/) | `not-yet-recruiting`: Not yet recruiting<br>`recruiting`: Recruiting (close)<br>`suspended`: Suspending (close) | Completed (`completed` or `terminated`) |
| [Clinical Trials Registry - India](https://ctri.nic.in/Clinicaltrials/CTRI_Dataset_and_Description.pdf) | `not-yet-recruiting`: Not Yet Recruiting<br>`recruiting`: Open to Recruitment (close)<br>`suspended`: Suspended (close)<br>`completed`: Completed (narrow)<br>`active-not-recruiting`: Closed to Recruitment of Participants | Other (Terminated) (`terminated` or `withdrawn`)<br>Not Applicable |
| [EU Clinical Trials Register (EudraCT)](https://www.clinicaltrialsregister.eu/doc/How_to_Search_EU_CTR.pdf) | `completed`: Completed<br>`suspended`: Temporarily Halted (narrow); Suspended by CA (narrow) | Ongoing<br>Prematurely Ended (`terminated` or `withdrawn`)<br>Trial now transitioned<br>Restarted (`recruiting`, `enrolling-by-invitation` or `active-not-recruiting`)<br>Not Authorised<br>Prohibited by CA (`terminated` or `withdrawn`)<br>GB - no longer in EU/EEA |
| [EU Clinical Trials Information System](https://www.ema.europa.eu/en/documents/other/clinical-trial-information-system-ctis-public-portal-summary_en.pdf) | `not-yet-recruiting`: Under evaluation (narrow); Authorised, recruitment pending (narrow)<br>`recruiting`: Authorised, recruiting (narrow); Ongoing, recruiting (narrow)<br>`active-not-recruiting`: Ongoing, recruitment ended<br>`suspended`: Temporarily halted (narrow); Suspended (narrow)<br>`withdrawn`: Expired (narrow) | Ended (`completed` or `terminated`)<br>Revoked (`terminated` or `withdrawn`)<br>Not authorised<br>Cancelled (perhaps `withdrawn`) |
| [UMIN Clinical Trials Registry (Japan)](https://www.umin.ac.jp/ctr/UMIN-CTR_Yougo.htm) | `not-yet-recruiting`: Preinitiation<br>`recruiting`: Open public recruiting; Recruiting<br>`enrolling-by-invitation`: Enrolling by invitation (close)<br>`suspended`: Suspended (close)<br>`active-not-recruiting`: No longer recruiting<br>`terminated`: Terminated<br>`completed`: Completed | Main results already published (`completed` or `terminated`) |
| [Japan Registry of Clinical Trials](https://www.mhlw.go.jp/content/10800000/000659474.pdf) | `not-yet-recruiting`: Pending<br>`recruiting`: Recruiting (close)<br>`suspended`: Suspended (close)<br>`active-not-recruiting`: Not Recruiting | Complete (`completed` or `terminated`) |
| [Clinical Research Information Service (Korea)](https://web.archive.org/web/20240713031335/https://cris.nih.go.kr/cris/resources/file/explain_en.pdf) | `not-yet-recruiting`: Not yet recruiting<br>`recruiting`: Recruiting (close)<br>`active-not-recruiting`: Active, not recruiting<br>`suspended`: Suspended (close)<br>`terminated`: Terminated<br>`completed`: Completed<br>`withdrawn`: Withdrawn | – |
| [JapicCTI (Japan, closed 2023)](http://web.archive.org/web/20190303213905/http://clinicaltrials.jp:80/cti-user/trial/Search.jsp) | `not-yet-recruiting`: preparing<br>`suspended`: suspended (narrow)<br>`terminated`: terminated<br>`completed`: completed | progressing (`recruiting`, `enrolling-by-invitation` or `active-not-recruiting`) |
| [China's drug trial platform (CDE)](http://www.chinadrugtrials.org.cn/) | `not-yet-recruiting`: 尚未招募<br>`recruiting`: 招募中 (close)<br>`active-not-recruiting`: 招募完成<br>`completed`: 已完成<br>`suspended`: 主动暂停 (narrow); IEC/IRB暂停 (narrow); 责令暂停 (narrow)<br>`terminated`: 主动终止 (narrow); IEC/IRB终止 (narrow); 责令终止 (narrow) | 进行中 |
| [Australian New Zealand Clinical Trials Registry](https://www.anzctr.org.au/docs/ANZCTR%20Data%20field%20explanation.pdf) | `not-yet-recruiting`: Not yet recruiting<br>`active-not-recruiting`: Active, not recruiting; Closed: follow-up continuing<br>`completed`: Completed; Closed: follow-up complete (close)<br>`withdrawn`: Withdrawn<br>`suspended`: Suspended (close); Temporary halt or suspended (close)<br>`terminated`: Stopped early; Terminated<br>`recruiting`: Open to recruitment<br>`enrolling-by-invitation`: Enrolling by invitation | Recruiting (`recruiting` or `enrolling-by-invitation`) |
| [Thai Clinical Trials Registry](https://www.thaiclinicaltrials.org/) | `not-yet-recruiting`: Pending (Not yet recruiting)<br>`recruiting`: Recruiting<br>`active-not-recruiting`: Active, not recruiting<br>`enrolling-by-invitation`: Enrolling by invitation<br>`completed`: Completed<br>`suspended`: Suspended<br>`terminated`: Terminated (Halted Prematurely)<br>`withdrawn`: Withdrawn | Unknown |
| [Sri Lanka Clinical Trials Registry](https://slctr.lk) | `not-yet-recruiting`: Pending<br>`recruiting`: Recruiting (close)<br>`suspended`: Suspended<br>`completed`: Complete: follow up complete | – |
| [Indonesia Clinical Research Registry](https://ina-crr.kemkes.go.id/en/studi) | `not-yet-recruiting`: Initial<br>`recruiting`: Recruit (close)<br>`suspended`: Suspended (close) | Complete (`active-not-recruiting`, `completed` or `terminated`) |
| [National Medical Research Register (Malaysia)](https://nmrr.gov.my/documents) | `not-yet-recruiting`: Not Yet Recruiting; Not yet Started<br>`recruiting`: Recruiting /Active Enrolment<br>`enrolling-by-invitation`: Enrolling by Invitation<br>`active-not-recruiting`: Active, not recruiting /Closed Enrolment<br>`completed`: Completed follow up (narrow); Study Complete (narrow); Completed Data Collection/Sampling (narrow); Study Completed (narrow)<br>`suspended`: Suspended<br>`terminated`: Terminated | Ongoing Data Collection/Sampling (`recruiting`, `enrolling-by-invitation` or `active-not-recruiting`) |
| [Philippine Health Research Registry](https://registry.healthresearch.ph/) | `not-yet-recruiting`: Pending<br>`recruiting`: Recruiting (close)<br>`terminated`: Terminated | Completed (`active-not-recruiting`, `completed` or `terminated`) |
| [Singapore's Clinical Trials Register (HSA)](https://www.hsa.gov.sg/other-regulations/clinical-trials/clinical-trials-register/) | `not-yet-recruiting`: Not Started Yet<br>`completed`: Completed (i.e. Last Patient Last Visit completed)<br>`suspended`: Suspension (narrow)<br>`terminated`: Clinical Trial Terminated | Ongoing<br>Premature Site Closure (`terminated` or `withdrawn`) |
| [Iranian Registry of Clinical Trials](https://irct.ir/search/advanced) | `not-yet-recruiting`: Not yet recruiting<br>`recruiting`: recruiting (close)<br>`suspended`: Suspended (close) | Recruitment complete (`active-not-recruiting`, `completed` or `terminated`)<br>Not enough for processing |
| [Pan African Clinical Trials Registry](https://pactr.samrc.ac.za/Search_v2.aspx) | `active-not-recruiting`: Active, not recruiting; Closed to recruitment,follow-up continuing (narrow)<br>`completed`: Completed<br>`not-yet-recruiting`: Not yet recruiting<br>`recruiting`: Recruiting (close)<br>`terminated`: Stopped early/ terminated<br>`suspended`: Suspended<br>`withdrawn`: Withdrawn | – |
| [South African National Clinical Trials Registry](https://sanctr.samrc.ac.za/Search_v2.aspx) | `active-not-recruiting`: Active, not recruiting; Closed to recruitment,follow-up continuing (narrow)<br>`completed`: Completed<br>`not-yet-recruiting`: Not yet recruiting<br>`recruiting`: Recruiting (close)<br>`terminated`: Stopped early/ terminated<br>`suspended`: Suspended<br>`withdrawn`: Withdrawn | – |
| [Brazilian Registry of Clinical Trials (ReBEC)](https://ensaiosclinicos.gov.br/pop_rebec.pdf) | `not-yet-recruiting`: not yet recruiting<br>`recruiting`: recruiting (close)<br>`suspended`: suspended (close)<br>`terminated`: terminated<br>`withdrawn`: withdrawn<br>`completed`: data analysis completed (narrow) | recruitment completed (`active-not-recruiting` or `completed`)<br>other |
| [Cuban Public Registry of Clinical Trials](https://rpcec.sld.cu/ensayos-reclutamiento) | `not-yet-recruiting`: Pending<br>`recruiting`: Recruiting (close)<br>`suspended`: Suspended (close) | Complete (`active-not-recruiting`, `completed` or `terminated`) |
| [Peruvian Clinical Trials Registry (REPEC)](https://www.digemid.minsa.gob.pe/Archivos/Normatividad/2017/DS_021-2017.pdf) | `completed`: Finalizado (close)<br>`suspended`: Suspendido<br>`terminated`: Terminación anticipada | Activo<br>Cancelado (`terminated` or `withdrawn`) |
| [Health Canada's search portal](https://www.canada.ca/en/health-canada/services/drugs-health-products/clinical-trials/search-portal/definitions.html) | `not-yet-recruiting`: Not yet recruiting<br>`recruiting`: Recruiting (close)<br>`active-not-recruiting`: Active, not recruiting<br>`suspended`: On hold | Closed (`completed` or `terminated`)<br>Unknown<br>No match, ongoing<br>Other |
| [Lebanon Clinical Trials Registry](https://lbctr.moph.gov.lb/Files/User%20Guide.pdf) | `not-yet-recruiting`: Pending<br>`recruiting`: Recruiting (close)<br>`suspended`: Suspended (close) | Not recruiting<br>Complete (`active-not-recruiting`, `completed` or `terminated`)<br>Other |
| [Saudi Clinical Trials Registry](https://doi.org/10.1159/000531696) | `not-yet-recruiting`: Under review (narrow)<br>`suspended`: On hold<br>`terminated`: Termination<br>`completed`: Completed | Rejected<br>Canceled (`terminated` or `withdrawn`)<br>Ongoing |
| [MyTrial (Israel)](https://ijhpr.biomedcentral.com/articles/10.1186/s13584-024-00643-7) | – | Recruitment not begun<br>Recruit<br>End Study<br>End Recruit |
| [Overview of Medical Research in the Netherlands (OMON)](https://onderzoekmetmensen.nl/en/search) | `recruiting`: Recruiting (close)<br>`not-yet-recruiting`: Pending; Recruiting will start<br>`completed`: Completed (close)<br>`withdrawn`: Will not start<br>`suspended`: Suspended<br>`terminated`: Prematurely terminated | Recruitment stopped (`active-not-recruiting`, `completed` or `terminated`)<br>Other<br>Ended with results (`completed` or `terminated`) |
| [Netherlands Trial Register (closed 2022, now in OMON)](http://web.archive.org/web/20211027084455/https://www.trialregister.nl/) | `not-yet-recruiting`: Planned<br>`recruiting`: Open for patient inclusion (close)<br>`active-not-recruiting`: Inclusion stopped, follow up | Stopped (`terminated` or `withdrawn`)<br>Stopped, trial finished (`completed` or `terminated`)<br>Recruitment status not public<br>Unknown |
| [Spanish Clinical Studies Registry (REec)](https://reec.aemps.es/) | `not-yet-recruiting`: No iniciado<br>`recruiting`: Reclutando (close)<br>`active-not-recruiting`: Fin Reclutamiento (close)<br>`suspended`: Interrumpido<br>`terminated`: Prematuro | Activo (`recruiting`, `enrolling-by-invitation` or `active-not-recruiting`)<br>EC Finalizado (`completed` or `terminated`) |
| [HMA-EMA Catalogue of real-world data studies](https://www.ema.europa.eu/en/documents/regulatory-procedural-guideline/user-guide-hma-ema-catalogues-real-world-data-sources-studies_en.pdf) | `not-yet-recruiting`: Planned<br>`withdrawn`: Cancelled<br>`terminated`: Discontinued | Ongoing<br>Finalised (`completed` or `terminated`) |
| [Clinical Trial Registry of Pakistan (DRAP)](https://ctr.dra.gov.pk/ctr?advance=true) | `not-yet-recruiting`: Not yet recruiting<br>`recruiting`: Recruiting<br>`enrolling-by-invitation`: Enrolling by invitation<br>`active-not-recruiting`: Active, not recruiting<br>`suspended`: Suspended<br>`terminated`: Terminated<br>`completed`: Completed<br>`withdrawn`: Withdrawn | Unknown status |
| [Nepal Clinical Trial Registry](https://npctr.nhrc.gov.np/) | `not-yet-recruiting`: Pending<br>`recruiting`: Recruiting (close)<br>`suspended`: Suspended (close)<br>`withdrawn`: Withdrawn<br>`active-not-recruiting`: Complete: follow-up continuing<br>`completed`: Complete: follow-up complete | Complete (`active-not-recruiting`, `completed` or `terminated`)<br>Other (Specify) |
| [Nigeria Clinical Trials Registry](https://web.archive.org/web/20161122180608/http://nctr.nhrec.net/1Trial_Reg.php) | `not-yet-recruiting`: Not yet recruiting<br>`recruiting`: Open to recruitment: actively recruiting participants (close)<br>`active-not-recruiting`: Closed to recruitment: follow up continuing<br>`completed`: Closed to recruitment: follow up complete (narrow); Completed: recruitment & data analysis complete (narrow)<br>`suspended`: Temporary halt or suspension<br>`terminated`: Terminated | – |
| [Colombia's clinical study finder (INVIMA)](https://www.invima.gov.co/estudios) | `not-yet-recruiting`: Activo no iniciado en Colombia; En Trámite (narrow)<br>`completed`: Completado<br>`suspended`: Suspendido | Activo<br>Cerrado (`completed` or `terminated`)<br>No Activo<br>Cerrado en Colombia (`completed` or `terminated`)<br>Terminado (`completed` or `terminated`) |
| [Kenya's Clinical Trials Registry](https://ctr.pharmacyboardkenya.org/applications) | `suspended`: Suspended (narrow) | Approved<br>Rejected<br>Stopped (`completed`, `terminated` or `withdrawn`) |
| [Egypt's Clinical Trials Registry (EDA)](https://edaegypt.gov.eg/media/5guh3f3k/ct-activity-reports_2023-2025-2.pdf) | `recruiting`: Recruiting (close)<br>`completed`: Completed<br>`suspended`: Suspended<br>`terminated`: Terminated | Approved<br>Recruitment completion (`active-not-recruiting`, `completed` or `terminated`)<br>Withdrawn (`terminated` or `withdrawn`) |

Taiwan FDA states no status.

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
