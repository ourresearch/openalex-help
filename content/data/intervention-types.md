---
title: "Intervention types"
updated: 2026-12-10
description: "The kinds of thing a clinical trial tests: drug, device, biological, procedure, radiation, behavioral, genetic, dietary supplement, combination product, diagnostic test or other. What each means and how to filter and group trials by them."
tags: ["reference"]
entity:
  example: "intervention-types/drug"
  api: "intervention-types"
  linksTo:
    - "clinical-trials"
---
An **intervention type** says what kind of thing a [clinical trial](/data/clinical-trials/) tests: a drug, a device, a surgery, a change in behavior. There are eleven, ClinicalTrials.gov's own list. Use them to find every device trial in a field, or to see how a condition's trials split between drugs and other treatments. An intervention type's OpenAlex ID looks like `https://openalex.org/intervention-types/drug`; list all eleven at [`api.openalex.org/intervention-types`](https://api.openalex.org/intervention-types).

Intervention types are a [vocabulary](/data/vocabulary/): OpenAlex records the type the registry states and infers none.

## About

Each of a trial's [`interventions`](/data/clinical-trials/#interventions) has one type, so a trial that compares a drug with surgery has both. Observational studies assign no intervention, but many still list one (the exposure they study), with its type.

## Values

| ID | Display name | Definition | Standard terms |
|----|--------------|------------|----------------|
| `drug` | Drug | A medicine or other chemical substance, including placebo. | ClinicalTrials.gov `DRUG`; ISRCTN "Drug" |
| `device` | Device | A medical device, including sham devices. | ClinicalTrials.gov `DEVICE`; ISRCTN "Device" |
| `biological` | Biological | A product made from living sources, such as a vaccine, blood product, cell or tissue therapy. | ClinicalTrials.gov `BIOLOGICAL`; ISRCTN "Biological/Vaccine" |
| `procedure` | Procedure | A surgical or other medical procedure. | ClinicalTrials.gov `PROCEDURE` |
| `radiation` | Radiation | A radiation therapy. | ClinicalTrials.gov `RADIATION` |
| `behavioral` | Behavioral | A behavioural intervention, such as psychotherapy, a lifestyle change or education. | ClinicalTrials.gov `BEHAVIORAL` |
| `genetic` | Genetic | A genetic intervention, such as gene transfer or a genetic test. | ClinicalTrials.gov `GENETIC` |
| `dietary-supplement` | Dietary supplement | A dietary supplement, such as a vitamin, mineral or herbal product. | ClinicalTrials.gov `DIETARY_SUPPLEMENT` |
| `combination-product` | Combination product | A product combining a drug, device or biological product. | ClinicalTrials.gov `COMBINATION_PRODUCT` |
| `diagnostic-test` | Diagnostic test | A test used to diagnose or screen for a condition. | ClinicalTrials.gov `DIAGNOSTIC_TEST` |
| `other` | Other | Any other intervention. | ClinicalTrials.gov `OTHER`; ISRCTN "Other" |

The live list is at [`api.openalex.org/intervention-types`](https://api.openalex.org/intervention-types).

## Attributes

The top-level fields on an **intervention type** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`display_name`](/data/common-attributes/#display_name), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/).

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this type, e.g. `https://openalex.org/intervention-types/drug`. The last segment is the value you filter on.

### `display_name`
*String.* The type's name, e.g. `Dietary supplement`.

### `description`
*String.* What the type means, in a sentence (the definitions in [Values](#values)).

### `standard_terms`
*List of objects.* The same type in other registries and standards: each `{vocabulary, term, url}`, in the shape [link types](/data/link-types/#standard_terms) use. It lists only terms that match one to one; registry values that don't are mapped when a trial is built (see [Values](#values)).

### `clinical_trials_count`
*Integer.* How many [clinical trials](/data/clinical-trials/) test at least one intervention of this type.

### `created_date`
*String.* When the type was added to OpenAlex. See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* When the record last changed. See [Common attributes](/data/common-attributes/#updated_date).

## In the API

The Intervention types endpoint is at [`api.openalex.org/intervention-types`](https://api.openalex.org/intervention-types). Fetch one by ID, [`/intervention-types/device`](https://api.openalex.org/intervention-types/device), or list all eleven. Types show up on [clinical trials](/data/clinical-trials/) in each of the trial's [`interventions`](/data/clinical-trials/#interventions).

```
# All eleven intervention types
https://api.openalex.org/intervention-types

# Device trials for a condition
https://api.openalex.org/clinical-trials?filter=interventions.type.id:device,conditions.search:atrial fibrillation

# A condition's trials by intervention type
https://api.openalex.org/clinical-trials?filter=conditions.search:depression&group_by=interventions.type.id
```
