---
title: "Trial phases"
updated: 2026-12-10
description: "The phases a clinical trial of a drug or biological product goes through (early phase 1, phase 1 to phase 4), what each means, how registries' own phase lists map to them, and how to filter and group trials by phase."
tags: ["reference"]
entity:
  example: "trial-phases/phase-3"
  api: "trial-phases"
  linksTo:
    - "clinical-trials"
---
A **trial phase** says how far a new drug or biological product has come on its way from the lab to patients: from the first doses in a few people to studies of an approved medicine in everyday use. There are five, ClinicalTrials.gov's own list, and every registry has one like it. Use them to find every phase 3 trial of a condition, or to see where a company's pipeline stands. A phase's OpenAlex ID looks like `https://openalex.org/trial-phases/phase-3`; list all five at [`api.openalex.org/trial-phases`](https://api.openalex.org/trial-phases).

Trial phases are a [vocabulary](/data/vocabulary/): OpenAlex records the phase the registry states and infers none.

## About

### More than one phase

A trial can list two phases when it runs them as one study, such as a phase 1/2 dose-finding trial that goes straight on to test efficacy. ClinicalTrials.gov records these as two phases, and so does OpenAlex: a phase 1/2 trial is in [`phases`](/data/clinical-trials/#phases) as both `phase-1` and `phase-2`, and is counted under each when you group by phase. Registries that write combined phases as one value ("Phase II/III", or an integrated phase II and III) map to two values the same way.

### What no value means

Most trials have no phase: observational studies, and interventional trials of things other than drugs, such as surgery, devices, behavior or diet, where phases don't apply. An empty [`phases`](/data/clinical-trials/#phases) list means the registry gave none, or said "not applicable".

## Values

| ID | Display name | Definition | ClinicalTrials.gov |
|----|--------------|------------|--------------------|
| `early-phase-1` | Early Phase 1 | Exploratory first-in-human trials of a very small dose in a few people, to learn how the drug behaves in the body before a phase 1 trial; no therapeutic aim. Formerly called phase 0. | `EARLY_PHASE1` |
| `phase-1` | Phase 1 | The first trials of a drug's safety and dosing in a small group of people, often healthy volunteers. | `PHASE1` |
| `phase-2` | Phase 2 | Trials of whether the drug works and how safe it is in a larger group of people who have the condition. | `PHASE2` |
| `phase-3` | Phase 3 | Large trials that test the drug against standard treatment or placebo, usually the evidence for approval. | `PHASE3` |
| `phase-4` | Phase 4 | Trials of a drug after approval, in everyday use, to learn more about its safety, benefits and best use. | `PHASE4` |

Other registries map in through [`standard_terms`](#standard_terms): the EU's "human pharmacology (phase I)" to "therapeutic use (phase IV)", ISRCTN's "Phase I" to "Phase IV", and the "Phase 0" some registries use, which maps to `early-phase-1`.

The live list is at [`api.openalex.org/trial-phases`](https://api.openalex.org/trial-phases).

## Attributes

The top-level fields on a **trial phase** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`display_name`](/data/common-attributes/#display_name), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/).

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this phase, e.g. `https://openalex.org/trial-phases/phase-3`. The last segment is the value you filter on.

### `display_name`
*String.* The phase's name, e.g. `Phase 3`.

### `description`
*String.* What the phase means, in a sentence (the definitions in [Values](#values)).

### `standard_terms`
*List of objects.* The same phase in other registries and standards, so you can map OpenAlex phases to them: each `{vocabulary, term, url, match}`, in the shape [link types](/data/link-types/#standard_terms) use, with `match` saying how close the term is (`exact`, `close`, `broad`, `narrow` or `related`).

### `clinical_trials_count`
*Integer.* How many [clinical trials](/data/clinical-trials/) list this phase.

### `created_date`
*String.* When the phase was added to OpenAlex. See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* When the record last changed. See [Common attributes](/data/common-attributes/#updated_date).

## In the API

The Trial phases endpoint is at [`api.openalex.org/trial-phases`](https://api.openalex.org/trial-phases). Fetch one by ID, [`/trial-phases/phase-3`](https://api.openalex.org/trial-phases/phase-3), or list all five. Phases show up on [clinical trials](/data/clinical-trials/) in [`phases`](/data/clinical-trials/#phases).

```
# All five phases
https://api.openalex.org/trial-phases

# Phase 3 trials that are recruiting now
https://api.openalex.org/clinical-trials?filter=phases.id:phase-3,status.id:recruiting

# Trials by phase
https://api.openalex.org/clinical-trials?group_by=phases.id
```
