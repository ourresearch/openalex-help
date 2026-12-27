---
title: "Checking references"
updated: 2026-12-25
description: "Check a reference list in one call: which works OpenAlex has, which DOIs belong to another paper, which titles, authors or years differ, and which works were retracted."
tags: ["api"]
synonyms: ["reference checker", "citation checker", "verify citations", "check a bibliography", "made-up references", "hallucinated citations", "wrong DOI", "retracted references"]
---
AI writing tools sometimes invent references. They also put a real DOI on the wrong paper, and looking up the DOI won't catch that, because the DOI exists.

Send up to 100 references as printed in one call to `POST https://api.openalex.org/references/check`. For each reference, you learn whether OpenAlex has the work it describes, where the reference and our record differ, whether each printed ID belongs to that work, and whether the work was retracted.

## Example

This reference gets the paper right but the year wrong: [*Deep learning*](https://doi.org/10.1038/nature14539) came out in 2015, not 2019.

```bash
curl https://api.openalex.org/references/check \
  -H "Authorization: Bearer $OPENALEX_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "references": [
      "LeCun Y, Bengio Y, Hinton G. Deep learning. Nature 2019;521:436-444. https://doi.org/10.1038/nature14539"
    ]
  }'
```

You need an API key. Send 1 to 100 strings in `references`, each 3 to 1,000 characters long. `results` keeps the order you sent them in.

The response shows `found` for the work, `match` for the DOI and `["year"]` in `differences`. We've shortened the `work` objects below.

```json
{
  "meta": {
    "count": 1,
    "found": 1,
    "uncertain": 0,
    "not_found": 0,
    "error": 0,
    "identifier_mismatches": 0,
    "text_searches": 0,
    "cost_usd": 0.001
  },
  "results": [
    {
      "raw_reference_string": "LeCun Y, Bengio Y, Hinton G. Deep learning. Nature 2019;521:436-444. https://doi.org/10.1038/nature14539",
      "status": "found",
      "matched_on": "identifier",
      "match_probability": 0.59,
      "work_id": "https://openalex.org/W2919115771",
      "work": {
        "title": "Deep learning",
        "publication_year": 2015,
        "is_retracted": false,
        "is_pulled": false
      },
      "differences": ["year"],
      "identifiers": [
        {
          "type": "doi",
          "value": "10.1038/nature14539",
          "status": "match",
          "work_id": "https://openalex.org/W2919115771",
          "work": {
            "title": "Deep learning",
            "publication_year": 2015
          }
        }
      ],
      "text_searched": false,
      "note": "The year printed is 2019, this work's is 2015."
    }
  ]
}
```

## Reading the results

The reference and its IDs get separate statuses. For example, this reference is printed in a published paper:

> Kim Y, Lee J, Shin J (2020) Dynamic capabilities, innovation strategies, and firm performance in financial technology (FinTech) companies. Sustainability 12(3):851. https://doi.org/10.3390/su12030851

The reference gets `not_found`, and the DOI gets `mismatch`: it belongs to [*Spatio-Temporal Usage Patterns of Dockless Bike-Sharing Service Linking to a Metro Station: A Case Study in Shanghai, China*](https://doi.org/10.3390/su12030851).

### Reference status

The reference's `status` tells you whether OpenAlex has the work it describes.

| `status` | Meaning |
|---|---|
| `found` | Yes. `work` is the work cited. If you sent only an ID, it means just that OpenAlex has the ID. |
| `uncertain` | Maybe. Compare the reference with the best candidate in `work` yourself. |
| `not_found` | We didn't find the work in OpenAlex. |
| `error` | We couldn't check this reference. We didn't charge you. Send it again. |

### Identifier status

`identifiers` has one entry per printed ID, up to four. We check DOIs, PMIDs, PMCIDs, arXiv IDs and OpenAlex IDs.

| `identifiers[].status` | Meaning |
|---|---|
| `match` | The ID belongs to the work described. |
| `mismatch` | The ID belongs to a different work, shown in this entry's `work`. |
| `not_found` | OpenAlex has no work with this ID. |
| `uncertain` | The ID exists, but we can't tell whether it belongs to the work described. |
| `not_compared` | The ID exists, but there was no text to compare it with. |

### Other fields

`differences` lists where the reference and the work in OpenAlex disagree: `title`, `authors` or `year`. Usually the reference is wrong, but sometimes our record is. A reference with a different title or authors is never `found`; at best it's `uncertain`. A `year` is listed when it's two or more off, and doesn't change the status. An empty list means we saw no difference, not that every detail is right.

Each `work` includes `id`, `doi`, `title`, `publication_year`, up to 10 `authors`, `source`, `is_retracted` and [`is_pulled`](/data/works/pulled/).

`match_probability` estimates how likely it is that the matched work is the one cited, from 0 to 1. It's `null` if you sent only an ID.

`note` explains the result in a sentence or two. It's for people: everything your code needs is in the other fields.

`meta` counts results by status and reports `identifier_mismatches`, `text_searches` and `cost_usd`.

## How it works

We look up the printed IDs first. If the rest of the reference describes the work we find, we're done.

Otherwise, we search OpenAlex by title, or by volume, page and year if there's no title. A small AI model picks the work cited from the best candidates, or none of them, and then compares its title and authors with those printed.

The [OpenAlex connector's `resolve_references` tool](/access/connector/) uses the same matcher.

## Accuracy and limits

**`not_found` doesn't prove a reference is made up.** OpenAlex doesn't have every work. Check books, theses, reports and older or non-English works by hand.

**`found` doesn't mean every word is right.** A reworded title can pass if the meaning stays the same. And someone who sets out to fool the checker probably can.

We tested it in December 2026 on 200 references from published papers that we hadn't used to build it. When it said `found`, it had the right work 98% of the time, and it found 87% of the cited works that OpenAlex has.

Of 100 made-up references, it marked none `found`. We also put another paper's DOI on 50 real references, and it caught all 50.

## Speed

A list of 100 references usually takes about 10 seconds. It can take a minute when we're busy, so set your client's timeout to at least 90 seconds.

Send lists one after another: each account can run one at a time, at up to 20 references a second. If a call comes too soon, you get a `429` with a `Retry-After` header and pay nothing.

A [new account](/api/authentication/#new-accounts) can spend $0.10 every 5 minutes until it has spent its first $1. That's about 100 references every 5 minutes.

## Price

**$1 per 1,000 references**, the same as [searches](/access/example-costs/): 10 credits ($0.001) each. A reference that comes back as `error` is free.

The free $1 a day covers 1,000 references. If you don't have enough credits for a whole list, we refuse it before checking any of it.

If a DOI is all you have, [look it up](/api/get-single-entities/) instead. That's free, and it tells you whether OpenAlex has the work.

## HTTP errors

We don't charge for requests that return these errors.

| HTTP status | `reason` | When to retry |
|---|---|---|
| `400` | `invalid_request` | After correcting the request |
| `413` | `too_large` | After reducing the request size |
| `429` | `reference_check` | After the wait in `Retry-After` |
| `429` | `first_dollar` | After the wait in `Retry-After`: your account is [new](/api/authentication/#new-accounts) |
| `429` | `insufficient_credits` or `daily_budget` | When you have enough credits |
| `503` | `search_overloaded` or `unavailable` | After the wait in `Retry-After` |

## What we keep

**We don't keep the references you send.** We log that your account made a call, how many references it had and how many we found, but not their text or their DOIs. If one of our own searches fails, its words can stay in an error log for up to 30 days. The AI model runs at an outside provider, which has agreed in writing to keep nothing you send and train on nothing.
