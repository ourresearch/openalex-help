---
title: "Map SDG Research"
updated: 2026-12-12
subtitle: "Compare how countries contribute to each UN Sustainable Development Goal and see who leads."
description: "Compare how countries contribute to the UN Sustainable Development Goals and find who leads each one"
tags: ["recipes","api"]
source_id: "guides/recipe-sdg-landscape"
source_url: "https://developers.openalex.org/guides/recipe-sdg-landscape"
source_updated: "2026-02-23"
card: "Every work carries automatic SDG tags — map global priorities with a few group_by calls."
---
The [UN Sustainable Development Goals](https://sdgs.un.org/goals) give a shared framework for classifying research by societal impact. OpenAlex tags works with SDGs automatically, so you can map the global landscape with a handful of `group_by` calls. We'll compare India and Brazil to show how national research priorities diverge. (Under 1¢)

> [!claude]
> You can ask instead: *"Compare how the US and India contribute to SDG 7, and which institutions lead on it."* Set up once: [Using OpenAlex with an AI assistant](/how-to/ai-assistants/).

## Step 1: See the global distribution

Group all works by SDG to see where the world's research effort goes:

```bash
https://api.openalex.org/works?group_by=sustainable_development_goals.id&per_page=5
```

```json
[
  {"key": "https://openalex.org/sdgs/3", "key_display_name": "Good health and well-being", "count": 65219677},
  {"key": "https://openalex.org/sdgs/4", "key_display_name": "Quality education", "count": 15071397},
  {"key": "https://openalex.org/sdgs/16", "key_display_name": "Peace, justice, and strong institutions", "count": 14180736},
  {"key": "https://openalex.org/sdgs/2", "key_display_name": "Zero hunger", "count": 11364023},
  {"key": "https://openalex.org/sdgs/9", "key_display_name": "Industry, innovation and infrastructure", "count": 10784073}
]
```

Health dominates globally — SDG 3 accounts for more tagged works than the next four combined. (Counts from 12 December 2026; yours will differ a little.)

## Step 2: Compare two countries

Filter by country code and group by SDG. Run one call per country:

```bash
# India
https://api.openalex.org/works?filter=authorships.institutions.country_code:IN&group_by=sustainable_development_goals.id&per_page=10

# Brazil
https://api.openalex.org/works?filter=authorships.institutions.country_code:BR&group_by=sustainable_development_goals.id&per_page=10
```

Each call returns the same shape — SDGs ranked by output. The rankings reveal different national priorities:

<div style="display: flex; justify-content: center;">
<table style="width: auto; border-left: 3px solid var(--primary); padding-left: 1rem;">
  <thead>
    <tr><th style="text-align: right;">#</th><th>India</th><th>Brazil</th></tr>
  </thead>
  <tbody>
    <tr><td style="text-align: right;">1</td><td>Good health and well-being</td><td>Good health and well-being</td></tr>
    <tr><td style="text-align: right;">2</td><td><strong>Industry, innovation and infrastructure</strong></td><td><strong>Quality education</strong></td></tr>
    <tr><td style="text-align: right;">3</td><td>Zero hunger</td><td>Zero hunger</td></tr>
    <tr><td style="text-align: right;">4</td><td><strong>Affordable and clean energy</strong></td><td><strong>Peace, justice, and strong institutions</strong></td></tr>
    <tr><td style="text-align: right;">5</td><td><strong>Responsible consumption and production</strong></td><td><strong>Industry, innovation and infrastructure</strong></td></tr>
  </tbody>
</table>
</div>

Both countries lead with health and have food security at #3, but India's #2 is industry, innovation and infrastructure (with clean energy at #4) while Brazil's is education (with peace, justice and strong institutions at #4). The full script below shows the gap as shares: education is 13.3% of Brazil's SDG tags but 2.7% of India's, and energy is 6.7% of India's but 2.1% of Brazil's.

## Step 3: Track a specific SDG over time

Pick an SDG and group by year to see growth trends. Here's SDG 13 (Climate Action):

```bash
https://api.openalex.org/works?filter=sustainable_development_goals.id:https://openalex.org/sdgs/13,publication_year:2015-2025&group_by=publication_year
```

```json
[
  {"key": "2025", "key_display_name": "2025", "count": 405513},
  {"key": "2024", "key_display_name": "2024", "count": 305417},
  {"key": "2021", "key_display_name": "2021", "count": 214318},
  {"key": "2018", "key_display_name": "2018", "count": 177973},
  {"key": "2015", "key_display_name": "2015", "count": 147633}
]
```

The response lists every year from 2015 to 2025, largest first (a few are shown here). Climate research output has grown every year since 2015, and 2025 is about a third higher than 2024.

## Step 4: Find leading institutions

Group by institution within an SDG to find who's producing the most research:

```bash
https://api.openalex.org/works?filter=sustainable_development_goals.id:https://openalex.org/sdgs/13&group_by=authorships.institutions.id&per_page=5
```

```json
[
  {"key": "https://openalex.org/I19820366", "key_display_name": "Chinese Academy of Sciences", "count": 103003},
  {"key": "https://openalex.org/I1294671590", "key_display_name": "Centre National de la Recherche Scientifique", "count": 50427},
  {"key": "https://openalex.org/I4210165038", "key_display_name": "University of Chinese Academy of Sciences", "count": 39503},
  {"key": "https://openalex.org/I99065089", "key_display_name": "Tsinghua University", "count": 21371},
  {"key": "https://openalex.org/I35440088", "key_display_name": "ETH Zurich", "count": 19036}
]
```

The Chinese Academy of Sciences produces about twice as much climate research as the next institution, CNRS, and Chinese institutions hold three of the top five places. Institution-level results can still include the occasional affiliation-matching oddity, so check any surprising name before you report it.

## Full script

This script compares any two countries' SDG profiles side by side:

```python
import requests

BASE = "https://api.openalex.org"

def api(endpoint, params):
    return requests.get(f"{BASE}/{endpoint}", params=params).json()

def sdg_profile(country_code):
    """Get a country's SDG distribution as {sdg_name: count}."""
    data = api("works", {
        "filter": f"authorships.institutions.country_code:{country_code}",
        "group_by": "sustainable_development_goals.id",
        "per_page": 17,
    })
    return {g["key_display_name"]: g["count"] for g in data["group_by"]}

# Compare two countries
country_a, country_b = "IN", "BR"
profile_a = sdg_profile(country_a)
profile_b = sdg_profile(country_b)

all_sdgs = sorted(set(profile_a) | set(profile_b),
                  key=lambda s: profile_a.get(s, 0) + profile_b.get(s, 0),
                  reverse=True)

total_a = sum(profile_a.values())
total_b = sum(profile_b.values())

print(f"{'SDG':<45} {country_a:>8} {country_b:>8}")
print("-" * 63)
for sdg in all_sdgs:
    share_a = profile_a.get(sdg, 0) / total_a
    share_b = profile_b.get(sdg, 0) / total_b
    print(f"  {sdg:<43} {share_a:>7.1%} {share_b:>7.1%}")
```

> **Note:**
> Works can be tagged with multiple SDGs, so the script's shares are shares of a country's SDG tags (they sum to 100%), not of its works. They still show relative emphasis — India, with 6.7% of its tags in energy against Brazil's 2.1%, puts proportionally more research effort there.
