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
A **trial status** says where a [clinical trial](/data/clinical-trials/) stands: still to start, recruiting participants, running with the participants it has, stopped, or finished. There are eight, [ClinicalTrials.gov's own](#where-the-list-comes-from), and other registries' words [map to them](#crosswalk). Use them to find trials people can join now, or to count how many trials in a field stopped early. A status's OpenAlex ID looks like `https://openalex.org/trial-statuses/recruiting`; list all eight at [`api.openalex.org/trial-statuses`](https://api.openalex.org/trial-statuses).

Trial statuses are a [vocabulary](/data/vocabulary/): OpenAlex records the status the registry states and never guesses one.

## About

### Where the list comes from

The eight are ClinicalTrials.gov's [Overall Recruitment Status](https://clinicaltrials.gov/policy/protocol-definitions), with its names. The U.S. National Library of Medicine maintains the list, and the eight haven't changed since 2007. OpenAlex uses it as it stands because others already do: [schema.org](https://schema.org/MedicalStudyStatus) and Wikidata list the same eight, HL7's FHIR standard for health records added the ones it lacked in 2023, and the trial registries of Germany, Thailand and Pakistan ask for the same eight, some in other words.

The World Health Organization's list for registries is shorter (Pending, Recruiting, Suspended, Complete, Other), and its "Complete" means only that recruiting is over. Two Alzheimer's trials show what that loses. [A trial of aducanumab](https://api.openalex.org/clinical-trials/nct:NCT02477800) was stopped early, so it is `terminated`. [A trial of lecanemab](https://api.openalex.org/clinical-trials/nct:NCT03887455) is full and still following its participants, so it is `active-not-recruiting`. WHO's list would call both Complete.

### When a trial has no status

A trial's [`status`](/data/clinical-trials/#status) is `null` when nobody has said where it stands now. There are two cases:

- **The last word is out of date.** The trial's completion date has passed, and its record has gone two years without an update. ClinicalTrials.gov calls this "Unknown status", and OpenAlex applies the same two-year rule to every other registry. What the registry last said is in [`last_known_status`](/data/clinical-trials/#last_known_status). About one trial in six is in this state.
- **The registry doesn't say which status it is.** It prints none, or a word that could mean several. ISRCTN's "Stopped", for example, doesn't say whether anyone had joined the trial. Then `last_known_status` is `null` too.

So `status.id:recruiting` finds only trials whose registry says they are recruiting now, and a stale "recruiting" never counts. In every case the registry's own words are in `raw_status`, on the trial's [registration](/data/clinical-trials/#registrations).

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
| [ISRCTN](https://www.isrctn.com/page/definitions) | Completed → `completed`<br>Recruiting → `recruiting`<br>No longer recruiting → `active-not-recruiting`<br>Not yet recruiting → `not-yet-recruiting`<br>Suspended → `suspended`<br>Enrolling by Invitation → `enrolling-by-invitation`<br>Stopped, when the record counts at least one participant → `terminated` | Completed, when the record was last updated before the trial's planned end and that end is more than two years past. ISRCTN works this word out from the planned date, so nobody has confirmed that the trial ended<br><br>Stopped, when it counts none: ISRCTN prints 0 until a count is reported |

## Values

The live list is at [`api.openalex.org/trial-statuses`](https://api.openalex.org/trial-statuses).

| ID | Display name | Definition |
|---|---|---|
| `not-yet-recruiting` | Not yet recruiting | The study has not started recruiting participants. |
| `recruiting` | Recruiting | The study is recruiting participants, whether or not anyone has enrolled yet. |
| `enrolling-by-invitation` | Enrolling by invitation | The study takes only people it invites, from a group the researchers chose in advance. |
| `active-not-recruiting` | Active, not recruiting | The study is under way, with participants being treated or examined, but is not recruiting new ones. |
| `completed` | Completed | The study ended normally, and participants are no longer being treated or examined. |
| `suspended` | Suspended | The study has stopped early but may start again. |
| `terminated` | Terminated | The study stopped early and will not start again. |
| `withdrawn` | Withdrawn | The study stopped before its first participant enrolled. |

## Crosswalk

How the eight compare with other lists, so you can match OpenAlex's statuses to data you already have. Terms were matched by what each list says they mean, not by the word: "Complete" is the end of recruiting at WHO, and the end of the trial in Japan's registry. A term with nothing after it means the same as ours. Otherwise a [`match`](#standard_terms) says how it differs: `close`, `broad` (theirs covers more), `narrow` (theirs covers less) or `related`.

### Standards

ClinicalTrials.gov, schema.org and Wikidata each have all eight under the same names. These three lists differ:

| ID | [WHO data set](https://www.who.int/tools/clinical-trials-registry-platform/network/who-data-set) | [HL7 FHIR (R5)](https://hl7.org/fhir/R5/codesystem-research-study-status.html) | NCI Thesaurus |
|---|---|---|---|
| `not-yet-recruiting` | Pending | In Review (narrow)<br>Approved (narrow)<br>Not yet recruiting | [Not Yet Enrolling](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C211610) |
| `recruiting` | Recruiting (close) | Recruiting<br>Active (close) | [Study is Recruiting](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C221713) |
| `enrolling-by-invitation` | Recruiting (broad) | Active (broad)<br>Enrolling by invitation | [Enrolling by Invitation](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C211611) |
| `active-not-recruiting` | Complete (broad) | Active, not recruiting<br>Closed to Accrual (close)<br>Closed to Accrual and Intervention (narrow) | [Study Closed to Accrual](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70751) (close)<br>[Study Closed to Accrual and Treatment](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70752) (narrow) |
| `completed` | Complete (broad) | Completed | [Completed Clinical Study](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70756) |
| `suspended` | Suspended (close) | Temporarily Closed to Accrual (close)<br>Temporarily Closed to Accrual and Intervention (narrow) | [Study on Hold](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70755) (close) |
| `terminated` | Complete (broad) | Administratively Completed<br>Terminated | [Study Terminated](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70757) |
| `withdrawn` | – | Withdrawn (close) | [Study Withdrawn](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C70758) (close) |

### Other registries

OpenAlex doesn't hold these registries' records. Their words are here so you can line up your own copies. Of these, [`standard_terms`](#standard_terms) in the API has only the EU Clinical Trials Information System's.

| Registry | Its words, and the nearest status | Words that mean no single status |
|---|---|---|
| [German Clinical Trials Register (DRKS)](https://drks.de/search/en) | Recruiting planned → `not-yet-recruiting`<br>Recruiting ongoing → `recruiting`<br>Enrolling by invitation → `enrolling-by-invitation`<br>Recruiting suspended on temporary hold (close) → `suspended`<br>Recruiting complete, study continuing → `active-not-recruiting`<br>Recruiting complete, study complete → `completed`<br>Recruiting stopped (after recruiting started) (close) → `terminated`<br>Recruiting withdrawn (before recruiting started) (narrow) → `withdrawn` | – |
| [ECLAIRE (France)](https://eclaire-api.sante.gouv.fr/documentation?filename=doc_technique.pdf) | À démarrer, Recrutement en attente → `not-yet-recruiting`<br>En cours, Recrutement ouvert (close) → `recruiting`<br>En cours, Recrutement fermé → `active-not-recruiting`<br>Suspendue, Recrutement fermé; Suspendue, Recrutement en attente → `suspended`<br>Terminée, Recrutement en attente (close); Terminée, Recrutement fermé (close); Terminée, Recrutement ouvert (close); Terminée, Archivée, Recrutement en attente (close); Terminée, Archivée, Recrutement fermé (close); Terminée, Archivée, Recrutement ouvert (close) → `completed`<br>Terminée (Fin anticipée), Recrutement en attente; Terminée (Fin anticipée), Recrutement fermé; Terminée (Fin anticipée), Recrutement ouvert; Terminée (Fin anticipée), Archivée, Recrutement en attente; Terminée (Fin anticipée), Archivée, Recrutement ouvert → `terminated` | À démarrer, Recrutement fermé<br>À démarrer, Recrutement ouvert<br>Prorogée, Recrutement en attente<br>Prorogée, Recrutement ouvert<br>En cours, Recrutement en attente<br>Archivée, Recrutement en attente (`completed`, `terminated` or `withdrawn`)<br>Archivée, Recrutement fermé (`completed`, `terminated` or `withdrawn`)<br>Expirée, Recrutement en attente (`terminated` or `withdrawn`)<br>Expirée, Recrutement ouvert (`terminated` or `withdrawn`)<br>Abandonnée, Recrutement en attente (`terminated` or `withdrawn`) |
| [HumRes (Switzerland)](https://www.humanforschung-schweiz.ch/en/trial-search/) | recruitment not started yet → `not-yet-recruiting`<br>recruitment ongoing (close) → `recruiting`<br>recruitment temporarily on hold (close) → `suspended` | recruitment completed (`active-not-recruiting`, `completed` or `terminated`)<br>Unknown |
| [RENIS (Argentina)](https://datos.salud.gob.ar/dataset/registro-nacional-de-investigaciones-en-salud-renis) | Finalizado (close) → `completed`<br>Activo incorporando pacientes (close) → `recruiting`<br>Activo no incorporando → `active-not-recruiting`<br>No iniciado aún → `not-yet-recruiting` | Suspendido (`suspended` or `terminated`) |
| [Health Canada's clinical trials database](https://health-products.canada.ca/api/documentation/cta-documentation-en.html) | – | `ONGOING`<br>`CLOSED` (`completed`, `terminated` or `withdrawn`)<br>`PENDING` |
| [WHO's search portal (ICTRP)](https://trialsearch.who.int/AdvSearch.aspx) | Recruiting (close) → `recruiting` | Not recruiting<br>Authorised<br>Not Available |
| [Chinese Clinical Trial Registry](https://www.chictr.org.cn/recruitmentstatusprojEN.html) | Pending → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Temporary halt (close) → `suspended` | Completed (`completed` or `terminated`) |
| [International Traditional Medicine Clinical Trial Registry](http://itmctr.ccebtcm.org.cn/) | Not yet recruiting → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Suspending (close) → `suspended` | Completed (`completed` or `terminated`) |
| [Clinical Trials Registry - India](https://ctri.nic.in/Clinicaltrials/CTRI_Dataset_and_Description.pdf) | Not Yet Recruiting → `not-yet-recruiting`<br>Open to Recruitment (close) → `recruiting`<br>Suspended (close) → `suspended`<br>Completed (narrow) → `completed`<br>Closed to Recruitment of Participants → `active-not-recruiting` | Other (Terminated) (`terminated` or `withdrawn`)<br>Not Applicable |
| [EU Clinical Trials Register (EudraCT)](https://www.clinicaltrialsregister.eu/doc/How_to_Search_EU_CTR.pdf) | Completed → `completed`<br>Temporarily Halted (narrow); Suspended by CA (narrow) → `suspended` | Ongoing<br>Prematurely Ended (`terminated` or `withdrawn`)<br>Trial now transitioned<br>Restarted (`recruiting`, `enrolling-by-invitation` or `active-not-recruiting`)<br>Not Authorised<br>Prohibited by CA (`terminated` or `withdrawn`)<br>GB - no longer in EU/EEA |
| [EU Clinical Trials Information System](https://www.ema.europa.eu/en/documents/other/clinical-trial-information-system-ctis-public-portal-summary_en.pdf) | Under evaluation (narrow); Authorised, recruitment pending (narrow) → `not-yet-recruiting`<br>Authorised, recruiting (narrow); Ongoing, recruiting (narrow) → `recruiting`<br>Ongoing, recruitment ended → `active-not-recruiting`<br>Temporarily halted (narrow); Suspended (narrow) → `suspended`<br>Expired (narrow) → `withdrawn` | Ended (`completed` or `terminated`)<br>Revoked (`terminated` or `withdrawn`)<br>Not authorised<br>Cancelled (`withdrawn`) |
| [UMIN Clinical Trials Registry (Japan)](https://www.umin.ac.jp/ctr/UMIN-CTR_Yougo.htm) | Preinitiation → `not-yet-recruiting`<br>Open public recruiting; Recruiting → `recruiting`<br>Enrolling by invitation (close) → `enrolling-by-invitation`<br>Suspended (close) → `suspended`<br>No longer recruiting → `active-not-recruiting`<br>Terminated → `terminated`<br>Completed → `completed` | Main results already published (`completed` or `terminated`) |
| [Japan Registry of Clinical Trials](https://www.mhlw.go.jp/content/10800000/000659474.pdf) | Pending → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Suspended (close) → `suspended`<br>Not Recruiting → `active-not-recruiting` | Complete (`completed` or `terminated`) |
| [Clinical Research Information Service (Korea)](https://web.archive.org/web/20240713031335/https://cris.nih.go.kr/cris/resources/file/explain_en.pdf) | Not yet recruiting → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Active, not recruiting → `active-not-recruiting`<br>Suspended (close) → `suspended`<br>Terminated → `terminated`<br>Completed → `completed`<br>Withdrawn → `withdrawn` | – |
| [JapicCTI (Japan, closed 2023)](http://web.archive.org/web/20190303213905/http://clinicaltrials.jp:80/cti-user/trial/Search.jsp) | preparing → `not-yet-recruiting`<br>suspended (narrow) → `suspended`<br>terminated → `terminated`<br>completed → `completed` | progressing (`recruiting`, `enrolling-by-invitation` or `active-not-recruiting`) |
| [China's drug trial platform (CDE)](http://www.chinadrugtrials.org.cn/) | 尚未招募 → `not-yet-recruiting`<br>招募中 (close) → `recruiting`<br>招募完成 → `active-not-recruiting`<br>已完成 → `completed`<br>主动暂停 (narrow); IEC/IRB暂停 (narrow); 责令暂停 (narrow) → `suspended`<br>主动终止 (narrow); IEC/IRB终止 (narrow); 责令终止 (narrow) → `terminated` | 进行中 |
| [Australian New Zealand Clinical Trials Registry](https://www.anzctr.org.au/docs/ANZCTR%20Data%20field%20explanation.pdf) | Not yet recruiting → `not-yet-recruiting`<br>Active, not recruiting; Closed: follow-up continuing → `active-not-recruiting`<br>Completed; Closed: follow-up complete (close) → `completed`<br>Withdrawn → `withdrawn`<br>Suspended (close); Temporary halt or suspended (close) → `suspended`<br>Stopped early; Terminated → `terminated`<br>Open to recruitment → `recruiting`<br>Enrolling by invitation → `enrolling-by-invitation` | Recruiting (`recruiting` or `enrolling-by-invitation`) |
| [Thai Clinical Trials Registry](https://www.thaiclinicaltrials.org/) | Pending (Not yet recruiting) → `not-yet-recruiting`<br>Recruiting → `recruiting`<br>Active, not recruiting → `active-not-recruiting`<br>Enrolling by invitation → `enrolling-by-invitation`<br>Completed → `completed`<br>Suspended → `suspended`<br>Terminated (Halted Prematurely) → `terminated`<br>Withdrawn → `withdrawn` | Unknown |
| [Sri Lanka Clinical Trials Registry](https://slctr.lk) | Pending → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Suspended → `suspended`<br>Complete: follow up complete → `completed` | – |
| [Indonesia Clinical Research Registry](https://ina-crr.kemkes.go.id/en/studi) | Initial → `not-yet-recruiting`<br>Recruit (close) → `recruiting`<br>Suspended (close) → `suspended` | Complete (`active-not-recruiting`, `completed` or `terminated`) |
| [National Medical Research Register (Malaysia)](https://nmrr.gov.my/documents) | Not Yet Recruiting; Not yet Started → `not-yet-recruiting`<br>Recruiting /Active Enrolment → `recruiting`<br>Enrolling by Invitation → `enrolling-by-invitation`<br>Active, not recruiting /Closed Enrolment → `active-not-recruiting`<br>Completed follow up (narrow); Study Complete (narrow); Completed Data Collection/Sampling (narrow); Study Completed (narrow) → `completed`<br>Suspended → `suspended`<br>Terminated → `terminated` | Ongoing Data Collection/Sampling (`recruiting`, `enrolling-by-invitation` or `active-not-recruiting`) |
| [Philippine Health Research Registry](https://registry.healthresearch.ph/) | Pending → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Terminated → `terminated` | Completed (`active-not-recruiting`, `completed` or `terminated`) |
| [Singapore's Clinical Trials Register (HSA)](https://www.hsa.gov.sg/other-regulations/clinical-trials/clinical-trials-register/) | Not Started Yet → `not-yet-recruiting`<br>Completed (i.e. Last Patient Last Visit completed) → `completed`<br>Suspension (narrow) → `suspended`<br>Clinical Trial Terminated → `terminated` | Ongoing<br>Premature Site Closure (`terminated` or `withdrawn`) |
| [Iranian Registry of Clinical Trials](https://irct.ir/search/advanced) | Not yet recruiting → `not-yet-recruiting`<br>recruiting (close) → `recruiting`<br>Suspended (close) → `suspended` | Recruitment complete (`active-not-recruiting`, `completed` or `terminated`)<br>Not enough for processing |
| [Pan African Clinical Trials Registry](https://pactr.samrc.ac.za/Search_v2.aspx) | Active, not recruiting; Closed to recruitment,follow-up continuing (narrow) → `active-not-recruiting`<br>Completed → `completed`<br>Not yet recruiting → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Stopped early/ terminated → `terminated`<br>Suspended → `suspended`<br>Withdrawn → `withdrawn` | – |
| [South African National Clinical Trials Registry](https://sanctr.samrc.ac.za/Search_v2.aspx) | Active, not recruiting; Closed to recruitment,follow-up continuing (narrow) → `active-not-recruiting`<br>Completed → `completed`<br>Not yet recruiting → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Stopped early/ terminated → `terminated`<br>Suspended → `suspended`<br>Withdrawn → `withdrawn` | – |
| [Brazilian Registry of Clinical Trials (ReBEC)](https://ensaiosclinicos.gov.br/pop_rebec.pdf) | not yet recruiting → `not-yet-recruiting`<br>recruiting (close) → `recruiting`<br>suspended (close) → `suspended`<br>terminated → `terminated`<br>withdrawn → `withdrawn`<br>data analysis completed (narrow) → `completed` | recruitment completed (`active-not-recruiting` or `completed`)<br>other |
| [Cuban Public Registry of Clinical Trials](https://rpcec.sld.cu/ensayos-reclutamiento) | Pending → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Suspended (close) → `suspended` | Complete (`active-not-recruiting`, `completed` or `terminated`) |
| [Peruvian Clinical Trials Registry (REPEC)](https://www.digemid.minsa.gob.pe/Archivos/Normatividad/2017/DS_021-2017.pdf) | Finalizado (close) → `completed`<br>Suspendido → `suspended`<br>Terminación anticipada → `terminated` | Activo<br>Cancelado (`terminated` or `withdrawn`) |
| [Health Canada's search portal](https://www.canada.ca/en/health-canada/services/drugs-health-products/clinical-trials/search-portal/definitions.html) | Not yet recruiting → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Active, not recruiting → `active-not-recruiting`<br>On hold → `suspended` | Closed (`completed` or `terminated`)<br>Unknown<br>No match, ongoing<br>Other |
| [Lebanon Clinical Trials Registry](https://lbctr.moph.gov.lb/Files/User%20Guide.pdf) | Pending → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Suspended (close) → `suspended` | Not recruiting<br>Complete (`active-not-recruiting`, `completed` or `terminated`)<br>Other |
| [Saudi Clinical Trials Registry](https://doi.org/10.1159/000531696) | Under review (narrow) → `not-yet-recruiting`<br>On hold → `suspended`<br>Termination → `terminated`<br>Completed → `completed` | Rejected<br>Canceled (`terminated` or `withdrawn`)<br>Ongoing |
| [MyTrial (Israel)](https://ijhpr.biomedcentral.com/articles/10.1186/s13584-024-00643-7) | – | Recruitment not begun<br>Recruit<br>End Study<br>End Recruit |
| [Overview of Medical Research in the Netherlands (OMON)](https://onderzoekmetmensen.nl/en/search) | Recruiting (close) → `recruiting`<br>Pending; Recruiting will start → `not-yet-recruiting`<br>Completed (close) → `completed`<br>Will not start → `withdrawn`<br>Suspended → `suspended`<br>Prematurely terminated → `terminated` | Recruitment stopped (`active-not-recruiting`, `completed` or `terminated`)<br>Other<br>Ended with results (`completed` or `terminated`) |
| [Netherlands Trial Register (closed 2022, now in OMON)](http://web.archive.org/web/20211027084455/https://www.trialregister.nl/) | Planned → `not-yet-recruiting`<br>Open for patient inclusion (close) → `recruiting`<br>Inclusion stopped, follow up → `active-not-recruiting` | Stopped (`terminated` or `withdrawn`)<br>Stopped, trial finished (`completed` or `terminated`)<br>Recruitment status not public<br>Unknown |
| [Spanish Clinical Studies Registry (REec)](https://reec.aemps.es/) | No iniciado → `not-yet-recruiting`<br>Reclutando (close) → `recruiting`<br>Fin Reclutamiento (close) → `active-not-recruiting`<br>Interrumpido → `suspended`<br>Prematuro → `terminated` | Activo (`recruiting`, `enrolling-by-invitation` or `active-not-recruiting`)<br>EC Finalizado (`completed` or `terminated`) |
| [HMA-EMA Catalogue of real-world data studies](https://www.ema.europa.eu/en/documents/regulatory-procedural-guideline/user-guide-hma-ema-catalogues-real-world-data-sources-studies_en.pdf) | Planned → `not-yet-recruiting`<br>Cancelled → `withdrawn`<br>Discontinued → `terminated` | Ongoing<br>Finalised (`completed` or `terminated`) |
| [Clinical Trial Registry of Pakistan (DRAP)](https://ctr.dra.gov.pk/ctr?advance=true) | Not yet recruiting → `not-yet-recruiting`<br>Recruiting → `recruiting`<br>Enrolling by invitation → `enrolling-by-invitation`<br>Active, not recruiting → `active-not-recruiting`<br>Suspended → `suspended`<br>Terminated → `terminated`<br>Completed → `completed`<br>Withdrawn → `withdrawn` | Unknown status |
| [Nepal Clinical Trial Registry](https://npctr.nhrc.gov.np/) | Pending → `not-yet-recruiting`<br>Recruiting (close) → `recruiting`<br>Suspended (close) → `suspended`<br>Withdrawn → `withdrawn`<br>Complete: follow-up continuing → `active-not-recruiting`<br>Complete: follow-up complete → `completed` | Complete (`active-not-recruiting`, `completed` or `terminated`)<br>Other (Specify) |
| [Nigeria Clinical Trials Registry](https://web.archive.org/web/20161122180608/http://nctr.nhrec.net/1Trial_Reg.php) | Not yet recruiting → `not-yet-recruiting`<br>Open to recruitment: actively recruiting participants (close) → `recruiting`<br>Closed to recruitment: follow up continuing → `active-not-recruiting`<br>Closed to recruitment: follow up complete (narrow); Completed: recruitment & data analysis complete (narrow) → `completed`<br>Temporary halt or suspension → `suspended`<br>Terminated → `terminated` | – |
| [Colombia's clinical study finder (INVIMA)](https://www.invima.gov.co/estudios) | Activo no iniciado en Colombia; En Trámite (narrow) → `not-yet-recruiting`<br>Completado → `completed`<br>Suspendido → `suspended` | Activo<br>Cerrado (`completed` or `terminated`)<br>No Activo<br>Cerrado en Colombia (`completed` or `terminated`)<br>Terminado (`completed` or `terminated`) |
| [Kenya's Clinical Trials Registry](https://ctr.pharmacyboardkenya.org/applications) | Suspended (narrow) → `suspended` | Approved<br>Rejected<br>Stopped (`completed`, `terminated` or `withdrawn`) |
| [Egypt's Clinical Trials Registry (EDA)](https://edaegypt.gov.eg/media/5guh3f3k/ct-activity-reports_2023-2025-2.pdf) | Recruiting (close) → `recruiting`<br>Completed → `completed`<br>Suspended → `suspended`<br>Terminated → `terminated` | Approved<br>Recruitment completion (`active-not-recruiting`, `completed` or `terminated`)<br>Withdrawn (`terminated` or `withdrawn`) |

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
  - `close`: nearly the same; the difference rarely matters.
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

# Trials of a condition that people can join now
https://api.openalex.org/clinical-trials?filter=status.id:recruiting,conditions.search:sickle cell

# How trials end: terminated, completed and withdrawn trials by start year
https://api.openalex.org/clinical-trials?filter=status.id:terminated|completed|withdrawn&group_by=start_year
```
