---
title: "Find Collaborators"
updated: 2026-12-12
subtitle: "Find institutions that lead in your fields but you rarely co-author with — your best untapped partners."
description: "Discover institutions you should be working with based on shared research topics"
tags: ["recipes","api"]
source_id: "guides/recipe-find-collaborators"
source_url: "https://developers.openalex.org/guides/recipe-find-collaborators"
source_updated: "2026-02-23"
card: "Cross your top topics with your co-author list to find leaders you’ve never worked with."
---
Which institutions are leaders in your fields that you haven't yet collaborated with? This recipe identifies who publishes in your top research areas, checks how much you already co-author with them, and flags rising stars. We'll use MIT as the example throughout. (Under 1¢)

> [!claude]
> You can ask instead: *"Which institutions publish most in [my institution]'s top research topics that we rarely coauthor with?"* It groups works by institution per topic and cross-checks coauthorship. Set up once: [Using OpenAlex with an AI assistant](/how-to/ai-assistants/).

## Part 1: Topic-based discovery

Find institutions publishing heavily in your research areas that you have few co-authored works with.

### Step 1: Find your top research topics

Group your institution's works by primary topic to see where you publish most:

```bash
https://api.openalex.org/works?filter=authorships.institutions.id:I63966007&group_by=primary_topic.id&per_page=5
```

```json
[
  {"key": "https://openalex.org/T10048", "key_display_name": "Particle physics theoretical and experimental studies", "count": 5356},
  {"key": "https://openalex.org/T10346", "key_display_name": "Magnetic confinement fusion research", "count": 4039},
  {"key": "https://openalex.org/T10039", "key_display_name": "Stellar, planetary, and galactic studies", "count": 2977},
  {"key": "https://openalex.org/T10224", "key_display_name": "Quantum Chromodynamics and Particle Interactions", "count": 2960},
  {"key": "https://openalex.org/T10744", "key_display_name": "Astrophysical Phenomena and Observations", "count": 2633}
]
```

### Step 2: Find who else publishes in those topics

For each topic, find the top institutions by output:

```bash
https://api.openalex.org/works?filter=primary_topic.id:T10048&group_by=authorships.institutions.id&per_page=10
```

```json
[
  {"key": "https://openalex.org/I67311998", "key_display_name": "European Organization for Nuclear Research", "count": 15809},
  {"key": "https://openalex.org/I1294671590", "key_display_name": "Centre National de la Recherche Scientifique", "count": 9321},
  {"key": "https://openalex.org/I2801876189", "key_display_name": "Deutsches Elektronen-Synchrotron DESY", "count": 8510}
]
```

### Step 3: Check existing collaboration levels

Use the `+` operator to count co-authored works between two institutions. The `meta.count` in the response is all you need:

```bash
https://api.openalex.org/works?filter=authorships.institutions.id:I63966007+I1294671590&per_page=1
```

```json
{"meta": {"count": 9360}}
```

MIT and CNRS share 9,360 co-authored works — a strong existing relationship. Typed into a browser, `+` works as written. From code, write the AND as a repeated filter instead (`filter=authorships.institutions.id:I63966007,authorships.institutions.id:I1294671590`): HTTP libraries such as Python's `requests` send `+` as `%2B`, which the API reads literally and rejects.

### Step 4: Spot rising institutions

Compare who's publishing in a topic now versus five years ago. Run the same `group_by` query for two time windows:

```bash
# Recent (2023–2025)
https://api.openalex.org/works?filter=primary_topic.id:T10048,publication_year:2023-2025&group_by=authorships.institutions.id&per_page=10

# Historical (2018–2020)
https://api.openalex.org/works?filter=primary_topic.id:T10048,publication_year:2018-2020&group_by=authorships.institutions.id&per_page=10
```

Institutions that appear in the recent top 10 but not in the historical list are rising fast. For particle physics, the University of Chinese Academy of Sciences is fourth in 2023–2025 with 910 works, and Peking University and Tsinghua University are in the recent top 10 too; none of the three is in the 2018–2020 top 10.

## Part 2: Find the gaps

Now compare who you *do* work with against who you *could* work with. A `group_by` on your own works lists your co-authoring institutions, but only the top 100:

```bash
https://api.openalex.org/works?filter=authorships.institutions.id:I63966007,publication_year:2020-2025&group_by=authorships.institutions.id&per_page=100
```

```json
[
  {"key": "https://openalex.org/I63966007", "key_display_name": "Massachusetts Institute of Technology", "count": 74608},
  {"key": "https://openalex.org/I136199984", "key_display_name": "Harvard University", "count": 9862},
  {"key": "https://openalex.org/I1294671590", "key_display_name": "Centre National de la Recherche Scientifique", "count": 3187}
]
```

For MIT, the 100th partner shares 925 works, so an institution missing from this list isn't one MIT never works with: Fermilab, fifth in particle physics, isn't on it, yet the two share 919 works since 2020. So check each candidate from Part 1 with its own co-authorship count (Step 3) instead. Institutions that rank highly in your topics but share few works with you are your biggest opportunities.

### Full script

This script combines both parts: finds your top topics, identifies who leads in each, flags rising institutions, and counts the works you've co-authored with each leader since 2020, one call per institution (about 70 calls for MIT, under 1¢). It reads your free [API key](/api/authentication/) from the `OPENALEX_API_KEY` environment variable.

```python
import os
import requests

BASE = "https://api.openalex.org"
API_KEY = os.environ["OPENALEX_API_KEY"]  # your free key
MY_INST = "I63966007"  # MIT

def api(endpoint, params):
    r = requests.get(f"{BASE}/{endpoint}", params={**params, "api_key": API_KEY})
    r.raise_for_status()
    return r.json()

# Co-authored works since 2020, one call per candidate. In code, write AND as a
# repeated filter: requests sends "+" as %2B, which the API reads literally.
shared = {}
def coauthored(iid):
    if iid not in shared:
        shared[iid] = api("works", {
            "filter": f"authorships.institutions.id:{MY_INST},"
                      f"authorships.institutions.id:{iid},"
                      "publication_year:2020-2025",
            "select": "id",
            "per_page": 1,
        })["meta"]["count"]
    return shared[iid]

# Get top 5 topics
topics = api("works", {
    "filter": f"authorships.institutions.id:{MY_INST}",
    "group_by": "primary_topic.id",
    "per_page": 5,
})["group_by"]

for topic in topics:
    tid = topic["key"].split("/")[-1]
    print(f"\n=== {topic['key_display_name']} ({topic['count']} works) ===")

    # Top institutions in this topic
    top_insts = api("works", {
        "filter": f"primary_topic.id:{tid}",
        "group_by": "authorships.institutions.id",
        "per_page": 15,
    })["group_by"]

    # Recent vs. historical for rising star detection
    recent = {g["key"].split("/")[-1] for g in api("works", {
        "filter": f"primary_topic.id:{tid},publication_year:2023-2025",
        "group_by": "authorships.institutions.id",
        "per_page": 15,
    })["group_by"]}

    historical = {g["key"].split("/")[-1] for g in api("works", {
        "filter": f"primary_topic.id:{tid},publication_year:2018-2020",
        "group_by": "authorships.institutions.id",
        "per_page": 15,
    })["group_by"]}

    rising = recent - historical

    for inst in top_insts:
        iid = inst["key"].split("/")[-1]
        if iid == MY_INST:
            continue

        tag = " ** RISING **" if iid in rising else ""
        print(f"  {inst['key_display_name']}: "
              f"{inst['count']} topic works, {coauthored(iid)} co-authored since 2020{tag}")
```

In MIT's fusion topic, for example, it shows the Max Planck Institute for Plasma Physics leading with 15,128 works but sharing only 146 with MIT since 2020, and Japan's National Institute for Fusion Science sharing 33 (12 December 2026).
