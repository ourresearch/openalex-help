---
title: "Intervention types"
updated: 2026-12-16
description: "The kinds of thing a clinical trial tests: drug, device, biological or vaccine, procedure or surgery, radiation, behavioral, genetic, dietary supplement, combination product, diagnostic test or other. What each means, why the list is ClinicalTrials.gov's, when an intervention has no type, and how the words of ICH M11, CDISC and trial registries map to it."
tags: ["reference"]
entity:
  example: "intervention-types/drug"
  api: "intervention-types"
  linksTo:
    - "clinical-trials"
---
An **intervention type** says what kind of thing a [clinical trial](/data/clinical-trials/) tests: a drug, a device, a surgery, a change in behavior. There are eleven, [ClinicalTrials.gov's own](#where-the-list-comes-from), and other registries' words [map to them](#crosswalk). Use them to find a field's device trials, or to count a condition's trials by the kind of treatment. An intervention type's OpenAlex ID looks like `https://openalex.org/intervention-types/drug`; list all eleven at [`api.openalex.org/intervention-types`](https://api.openalex.org/intervention-types).

Intervention types are a [vocabulary](/data/vocabulary/): OpenAlex records the type the registry states and never guesses one.

## About

### Where the list comes from

The eleven are ClinicalTrials.gov's [Intervention Type](https://clinicaltrials.gov/policy/protocol-definitions), with its names. The U.S. National Library of Medicine maintains the list, which last changed in 2017. OpenAlex uses it as it stands because other registries already do: those of Argentina, Brazil, Cuba, Malaysia, South Korea and Thailand, and the UK's ISRCTN, use it or a close copy.

Drug regulators agreed on a newer list in 2025, [ICH M11](https://www.ich.org/page/multidisciplinary-guidelines). It is nearly the same, but it counts vaccines apart from other biologicals and surgery apart from other procedures, and it has no Other. ClinicalTrials.gov's types don't make either distinction, so OpenAlex couldn't fill that list. ICH M11's types fit inside these eleven, as [Standards](#standards) shows. [Why this list, at length](https://github.com/ourresearch/openalex-clinical-trials/blob/main/docs/intervention-types.md) goes through every list we considered.

Taking a list as it stands means taking its limits. Vaccines are in `biological` with antibodies and blood products, so the type can't pick them out; search the names instead, with `interventions.search:vaccine`. Exercise and physiotherapy have no type of their own: registrants file them mostly under `other` and `behavioral`.

### The registry's type, not ours

In the [Diabetes Prevention Program](https://api.openalex.org/clinical-trials/nct:NCT00004992), the lifestyle program is `behavioral`, and metformin and the placebo are each `drug`. A trial matches a type if any of its [interventions](/data/clinical-trials/#interventions) has it, so that trial is in both `interventions.type.id:behavioral` and `interventions.type.id:drug`. Because a placebo pill is a `drug`, a trial can match `drug` without testing one.

Some registries state one type for the whole trial. ISRCTN and RENIS do, so a trial one of them leads has one entry in `interventions`, which holds that type and may have no name.

Observational studies assign no intervention, but many still list one (the exposure they study), with its type.

### When an intervention has no type

`type` is `null` when the registry states no type, or a word that doesn't say which, such as ISRCTN's "Mixed". That is different from `other`, which means the registry itself says Other. Filtering on `null` finds trials where no intervention has a type, including trials that list no intervention. A trial with one `drug` and one untyped intervention doesn't match:

```
https://api.openalex.org/clinical-trials?filter=interventions.type.id:null
```

### How registries' words become a type

This is what OpenAlex does with each word its registries print. An intervention with a word not listed here has a `null` type until the word is added.

| Registry | Its words, and the type each one becomes | Words that become no single type |
|---|---|---|
| [ClinicalTrials.gov](https://clinicaltrials.gov/api/v2/studies/enums) | `DRUG` → `drug`<br>`DEVICE` → `device`<br>`BIOLOGICAL` → `biological`<br>`PROCEDURE` → `procedure`<br>`RADIATION` → `radiation`<br>`BEHAVIORAL` → `behavioral`<br>`GENETIC` → `genetic`<br>`DIETARY_SUPPLEMENT` → `dietary-supplement`<br>`COMBINATION_PRODUCT` → `combination-product`<br>`DIAGNOSTIC_TEST` → `diagnostic-test`<br>`OTHER` → `other` | – |
| [ISRCTN](https://www.isrctn.com/page/definitions) | Drug → `drug`<br>Device → `device`<br>Biological/Vaccine → `biological`<br>Procedure/Surgery → `procedure`<br>Behavioural → `behavioral`<br>Supplement → `dietary-supplement`<br>Genetic → `genetic`<br>Other → `other` | Mixed: several types, not said which<br>Drug/Device: a drug, a device or both, not said which<br>Not Specified |
| [RENIS (Argentina)](https://datos.salud.gob.ar/) | Medicamento → `drug`<br>Biológico/Vacunas → `biological`<br>Dispositivo → `device`<br>Comportamiento → `behavioral`<br>Procedimiento/Cirugía → `procedure`<br>Suplemento dietario → `dietary-supplement`<br>Radiación → `radiation`<br>Diagnóstico → `diagnostic-test`<br>Otro → `other` | Terapia génica o celular |

DRKS (Germany), ECLAIRE (France), HumRes (Switzerland), Health Canada and Taiwan FDA state no type, so a trial one of them leads has none.

## Values

The live list is at [`api.openalex.org/intervention-types`](https://api.openalex.org/intervention-types).

| ID | Display name | Definition |
|---|---|---|
| `drug` | Drug | A medicine or other chemical substance, including placebo. |
| `device` | Device | A medical device, including a sham device. |
| `biological` | Biological/Vaccine | A product made from living sources, such as a vaccine, an antibody or a blood product. |
| `procedure` | Procedure/Surgery | An operation or other medical procedure. |
| `radiation` | Radiation | Treatment with radiation, such as radiotherapy. |
| `behavioral` | Behavioral | An intervention that works through behavior, such as psychotherapy or lifestyle counseling. |
| `genetic` | Genetic | A genetic intervention, including gene transfer, stem cells and recombinant DNA. |
| `dietary-supplement` | Dietary Supplement | A supplement to the diet, such as vitamins or minerals. |
| `combination-product` | Combination Product | A product that combines two or more of: a drug, a device, a biological product. |
| `diagnostic-test` | Diagnostic Test | A test used to find or identify a condition, such as imaging or a laboratory test. |
| `other` | Other | A treatment the registry itself lists as Other, such as usual care, exercise or physiotherapy. A treatment with no stated type has no type, not Other. |

## Crosswalk

How the eleven compare with other lists, so you can line them up with data you already have.

This section compares lists; it isn't what OpenAlex does with a registry's word, which is in [How registries' words become a type](#how-registries-words-become-a-type). A term with nothing after it is an exact match. `close` is similar but not the same, `broad` means their term covers more than ours, `narrow` means it covers less, and `related` means it only bears on ours.

### Standards

ICH M11 is the drug regulators' template for trial protocols, and CDISC SDTM is the format for trial data sent to them.

| ID | ICH M11 | CDISC SDTM |
|---|---|---|
| `drug` | [Drug](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C1909) | [DRUG](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C1909) |
| `device` | [Medical Device](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C16830) | [DEVICE](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C16830) |
| `biological` | [Biologic](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C307) (narrow)<br>[Vaccine](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C923) (narrow) | [BIOLOGIC](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C307) (narrow)<br>[VACCINE](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C923) (narrow) |
| `procedure` | [Non-Surgical Procedure](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C218507) (narrow)<br>[Surgery](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C15329) (narrow) | [PROCEDURE](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C98769)<br>[NON-SURGICAL PROCEDURE](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C218507) (narrow)<br>[SURGERY](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C15329) (narrow) |
| `radiation` | [Radiation](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C15313) | [RADIATION](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C15313) |
| `behavioral` | [Behavioral](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C15184) | [BEHAVIORAL THERAPY](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C15184) |
| `genetic` | [Genetic](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C15238) (narrow) | [GENETIC](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C15238) (narrow) |
| `dietary-supplement` | [Dietary Supplement](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C1505) | [DIETARY SUPPLEMENT](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C1505) |
| `combination-product` | [Combination Product](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C54696) | [COMBINATION PRODUCT](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C54696) |
| `diagnostic-test` | [Diagnostic](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C18020) | [DIAGNOSTIC TEST](https://evsexplore.semantics.cancer.gov/evsexplore/concept/ncit/C18020) |
| `other` | – | – |

### Other registries

We read the type words of more than 40 registries, including ones OpenAlex doesn't hold yet. How each word compares is in [a table you can download](https://github.com/ourresearch/openalex-clinical-trials/blob/main/crosswalks/intervention-types.csv), with [a guide to its columns](https://github.com/ourresearch/openalex-clinical-trials/blob/main/crosswalks/README.md).

## Attributes

The top-level fields on an **intervention type** object. Attributes shared with other entities ([`id`](/data/common-attributes/#id), [`display_name`](/data/common-attributes/#display_name), [`created_date`](/data/common-attributes/#created_date), [`updated_date`](/data/common-attributes/#updated_date)) are documented once on [Common attributes](/data/common-attributes/).

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this type, e.g. `https://openalex.org/intervention-types/drug`. The last segment is the value you filter on.

### `display_name`
*String.* The type's name, as ClinicalTrials.gov prints it, e.g. `Dietary Supplement`.

### `description`
*String.* What the type means, in a sentence (the definitions in [Values](#values)).

### `standard_terms`
*List of objects.* The terms other lists use for this type or something near it, in the shape [link types](/data/link-types/#standard_terms) use. Each object has:

- `vocabulary`: the list's name, e.g. `ICH M11 Intervention Type`.
- `term`: the term as that list spells it, e.g. `Vaccine`.
- `url`: where that list is published.
- `match`: how close their term is to ours, as a [SKOS mapping level](https://www.w3.org/TR/skos-reference/#mapping).
  - `exact`: the same type.
  - `close`: similar, but not the same.
  - `broad`: their term also covers more than ours.
  - `narrow`: their term covers only part of ours.
  - `related`: something else that bears on it.

A term here is near ours; it isn't always a word OpenAlex turns into this type (see [Crosswalk](#crosswalk)).

### `clinical_trials_count`
*Integer.* How many [clinical trials](/data/clinical-trials/) list at least one intervention of this type. A trial with several types counts under each.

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

# A condition's trials by intervention type (a trial with two types is in both groups)
https://api.openalex.org/clinical-trials?filter=conditions.search:depression&group_by=interventions.type.id
```
