---
title: "Tag Aboutness"
updated: 2026-12-12
description: "Tag your own text with OpenAlex topics and keywords"
tags: ["api"]
source_id: "guides/aboutness"
source_url: "https://developers.openalex.org/guides/aboutness"
source_updated: "2026-02-18"
---
The `/text` endpoint lets you tag free text with OpenAlex's "aboutness" assignments: [topics](/data/topics/) (with their subfield, field, and domain) and [keywords](/data/keywords/). Give it the title and abstract of an unpublished paper, a grant proposal, or any other text, and you get back the same labels OpenAlex assigns to indexed works.

## Request format

Send a `title` and optional `abstract` via GET or POST:

```bash
GET https://api.openalex.org/text/topics?title=type%201%20diabetes%20research%20for%20children
```

For a POST, send the same two fields as JSON.

## Available endpoints

| Endpoint | Returns |
|----------|---------|
| `/text/topics` | Topics for your text, with `primary_topic` and each topic's subfield, field, and domain |
| `/text/keywords` | Keywords for your text |
| `/text` | Both in one request |

Keywords come from the same model and vocabulary that tag every work in OpenAlex, so every keyword id resolves at `api.openalex.org/keywords/<slug>` and works as a [`keywords.id`](/data/works/attributes/#keywords) filter. Keywords the model writes that aren't in the vocabulary are left out; synonyms are returned under their vocabulary heading.

## Example response

```bash
GET https://api.openalex.org/text?title=type%201%20diabetes%20research%20for%20children
```

```json
{
  "meta": {
    "keywords_count": 3,
    "topics_count": 3
  },
  "keywords": [
    {"id": "https://openalex.org/keywords/type-1-diabetes", "display_name": "type 1 diabetes", "score": 0.996},
    {"id": "https://openalex.org/keywords/pediatric-diabetes", "display_name": "pediatric diabetes", "score": 0.848},
    {"id": "https://openalex.org/keywords/children", "display_name": "children", "score": 0.635}
  ],
  "primary_topic": {
    "id": "https://openalex.org/T10560",
    "display_name": "Diabetes Management and Research",
    "score": 0.995,
    "subfield": {
      "id": "https://openalex.org/subfields/2712",
      "display_name": "Endocrinology, Diabetes and Metabolism"
    },
    "field": {
      "id": "https://openalex.org/fields/27",
      "display_name": "Medicine"
    },
    "domain": {
      "id": "https://openalex.org/domains/4",
      "display_name": "Health Sciences"
    }
  },
  "topics": [
    { "...": "the same three topics, best first" }
  ]
}
```

Topics come from the same classifier that assigns topics to every work in OpenAlex (a fine-tuned Qwen3-8B; see [how topics are assigned](/data/topics/#assigning-topics-to-works)). A topic's score is the model's calibrated probability that it is the text's main topic, from 0 to 1, so the 2nd and 3rd topics often score close to 0. The service doesn't see a journal name, so results for a published paper can differ slightly from the work's own topics. Keyword scores are the model's confidence, from 0 to 1, on the same scale as the `score` on a work's keywords; keywords are listed best first. If your text says nothing about its subject, `keywords` can be empty. `/text/topics` and `/text/keywords` return the same objects with a single `count` in `meta`.

If the topic classifier cannot place a text, `topics` is empty and `meta.note` says why. This happens with short or non-descriptive titles, such as a bare project or institution name. Sending an `abstract` alongside the `title` gives the classifier much more to work with.

## The previous topic classifier (`version=1`)

In October 2026 OpenAlex [switched to a new topic classifier](https://blog.openalex.org/same-topics-better-assignments/). The topics themselves didn't change, only which works are assigned to them. If you need to tag new text the old way, for example to extend a series you built on the old assignments, add `version=1` to any `/text` or `/text/topics` request:

```bash
GET https://api.openalex.org/text/topics?title=type%201%20diabetes%20research%20for%20children&version=1
```

The response has the same shape, and `meta.note` says which classifier answered. `version=1` works until **13 January 2027**; leave it out, or send `version=2`, for the current classifier. Keywords are the same either way.

`version=1` tags new text only. For the old topics of works already in OpenAlex, download the [frozen version 1 assignments](https://github.com/ourresearch/openalex-topic-classification/releases/tag/v2.0.0) (every work's old topics and scores as of 5 October 2026). The old classifier's [code](https://github.com/ourresearch/openalex-topic-classification/tree/main/v1) and [weights](https://zenodo.org/records/10568402) stay public, so you can also run it yourself after January. More in [Topics: what changed in October 2026](/data/topics/#what-changed-in-october-2026-and-using-the-old-topics).

## Limits

| Constraint | Value |
|------------|-------|
| Text length | 20-2000 characters, title and abstract combined |
| Rate limit | The API's general limit: 10 requests per second with no key, 30 with a free key ([per-second limits](/api/authentication/#per-second-limits)) |
| Cost | $0.01 per request |

Calls work without an API key, but the free daily allowance without one is small. [Get a free key](/api/authentication/) for anything more than a few calls, especially if you'll go on to search works with the keywords you get back.

## Use it to choose keywords for a search

Send a description of your topic, look up the keywords that come back, and keep the ones that fit. A [title, abstract and keywords search](/api/searching/#keywords-in-search) already matches the keywords your own phrases name ("remote work" finds works tagged `remote-work`), so the keywords worth adding are the ones that mean your topic in other words. If your topic has several parts, add them part by part, so every part still has to match. In [OQL](/access/oql/):

```
get works where (title-abstract-keywords has ("remote work" OR telework) or keyword is [remote work](remote-work)) and (title-abstract-keywords has (wellbeing OR "well-being") or keyword is [employee health](employee-health))
```

This is a good job for an AI agent; [Finding papers with keywords](/how-to/finding-papers-with-keywords/) has a tested prompt.
