---
title: "Trial statuses"
updated: 2026-12-10
description: "Where a clinical trial stands: not yet recruiting, recruiting, enrolling by invitation, active but not recruiting, suspended, terminated, completed or withdrawn. What each means, what an unknown status becomes, how registries' statuses map in, and how to filter and group trials by status."
tags: ["reference"]
entity:
  example: "trial-statuses/recruiting"
  api: "trial-statuses"
  linksTo:
    - "clinical-trials"
---
A **trial status** says where a [clinical trial](/data/clinical-trials/) stands: still to start, recruiting participants, running with the participants it has, stopped, or finished. There are eight, ClinicalTrials.gov's recruitment statuses, and other registries' statuses map to them. Use them to find trials people can join now, or to count how many trials in a field stopped early. A status's OpenAlex ID looks like `https://openalex.org/trial-statuses/recruiting`; list all eight at [`api.openalex.org/trial-statuses`](https://api.openalex.org/trial-statuses).

Trial statuses are a [vocabulary](/data/vocabulary/): OpenAlex records the status the registry states and infers none.

## About

### Unknown status

A registry's status is only as fresh as the registrant's last update. ClinicalTrials.gov marks a trial "unknown status" when its completion date has passed and its status has not been confirmed for two years. OpenAlex doesn't turn that into a ninth value: the trial's [`status`](/data/clinical-trials/#status) is `null`, and the last status the registry stated is in [`last_known_status`](/data/clinical-trials/#last_known_status). So `status.id:recruiting` finds only trials whose registry says they are recruiting now, and a stale "recruiting" never counts. To include trials last known to be recruiting, filter on `last_known_status.id:recruiting`.

### One status per registration

Each of a trial's [registrations](/data/clinical-trials/#registrations) keeps its own registry's status, mapped to these values, with the registry's own words in `raw_status`. The trial's top-level status is its primary registration's.

## Values

| ID | Display name | Definition | Standard terms |
|----|--------------|------------|----------------|
| `not-yet-recruiting` | Not yet recruiting | The study has not started enrolling participants. | ClinicalTrials.gov `NOT_YET_RECRUITING`; WHO "Pending" |
| `recruiting` | Recruiting | The study is enrolling participants. | ClinicalTrials.gov `RECRUITING`; WHO "Recruiting"; EU register "Restarted" |
| `enrolling-by-invitation` | Enrolling by invitation | The study is enrolling participants, but only people it invites. | ClinicalTrials.gov `ENROLLING_BY_INVITATION` |
| `active-not-recruiting` | Active, not recruiting | The study is under way, with participants being treated or followed, but is no longer enrolling. | ClinicalTrials.gov `ACTIVE_NOT_RECRUITING` |
| `suspended` | Suspended | The study has stopped early for now and may start again. | ClinicalTrials.gov `SUSPENDED`; WHO "Suspended"; EU register "Temporarily Halted" |
| `terminated` | Terminated | The study stopped early after enrolling participants and will not start again. | ClinicalTrials.gov `TERMINATED`; EU register "Prematurely Ended" |
| `completed` | Completed | The study has ended normally, and participants are no longer being examined or treated. | ClinicalTrials.gov `COMPLETED`; EU register "Completed" |
| `withdrawn` | Withdrawn | The study stopped before enrolling its first participant. | ClinicalTrials.gov `WITHDRAWN` |

[`standard_terms`](#standard_terms) lists the statuses of other registries that match one to one, such as the EU register's "Prematurely Ended" for `terminated`. Others are mapped when a trial is built: DRKS's "recruiting complete, study continuing" becomes `active-not-recruiting`, and a status about approval rather than recruitment (the EU's "Not authorised" or "Revoked") becomes `withdrawn` when the trial is known to have enrolled no one, `terminated` when it is known to have enrolled people, and no status when that isn't known. Each registration keeps the registry's own words in `raw_status`.

The live list is at [`api.openalex.org/trial-statuses`](https://api.openalex.org/trial-statuses).

## Attributes

The top-level fields on a **trial status** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`display_name`](/data/common-attributes/#display_name), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/).

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this status, e.g. `https://openalex.org/trial-statuses/recruiting`. The last segment is the value you filter on.

### `display_name`
*String.* The status's name, e.g. `Active, not recruiting`.

### `description`
*String.* What the status means, in a sentence (the definitions in [Values](#values)).

### `standard_terms`
*List of objects.* The same status in other registries and standards: each `{vocabulary, term, url}`, in the shape [link types](/data/link-types/#standard_terms) use. It lists only terms that match one to one; registry values that don't are mapped when a trial is built (see [Values](#values)).

### `clinical_trials_count`
*Integer.* How many [clinical trials](/data/clinical-trials/) have this status. Trials with a `null` status (unknown) are not counted.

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
