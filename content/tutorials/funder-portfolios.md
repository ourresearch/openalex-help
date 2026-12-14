---
title: "Funder Portfolios"
updated: 2026-12-14
subtitle: "See what a funder supports: its top fields, how its focus shifts over time, and which institutions publish the most funded work."
description: "Map what a funding agency invests in by field, track shifts over time, and find the top institutions"
tags: ["recipes","api"]
source_id: "guides/recipe-funder-portfolio"
source_url: "https://developers.openalex.org/guides/recipe-funder-portfolio"
source_updated: "2026-02-23"
card: "Watch a funder’s priorities drift over a decade — and which institutions publish the most funded work."
---
What does a funder actually invest in? How has their portfolio shifted over the past decade? This recipe maps a funder's research output by field, detects shifting priorities, and identifies the institutions that publish the most funded work. We'll use the US National Science Foundation as the example. The numbers are from 12 December 2026, so yours will differ a little. (Under 1¢)

> [!claude]
> You can ask instead: *"Map what [funder] funds by field, how that shifted over the last decade, and the institutions that publish the most of it."* One call profiles the portfolio. Set up once: [Using OpenAlex with an AI assistant](/how-to/ai-assistants/).

## Step 1: Find the funder

Search by name to get the funder ID:

```bash
https://api.openalex.org/funders?search=national+science+foundation&per_page=3&select=id,display_name,works_count,awards_count
```

```json
[
  {"id": "https://openalex.org/F4320306076", "display_name": "National Science Foundation", "works_count": 2279592, "awards_count": 693118},
  {"id": "https://openalex.org/F4320321001", "display_name": "National Natural Science Foundation of China", "works_count": 5390548, "awards_count": 1176092},
  {"id": "https://openalex.org/F4320322243", "display_name": "Iran National Science Foundation", "works_count": 23259, "awards_count": 6325}
]
```

NSF is `F4320306076`, with 2.3M funded works and 693K awards. (The totals below are a little lower: lists of works [leave some out by default](/data/works/corpus/), and `works_count` includes them.)

## Step 2: Map the portfolio by field

Group funded works by research field to see where the effort goes. Filter on `funders.id`, which finds every work that credits the funder; `awards.funder_id` finds only the works that name one of its grants.

```bash
https://api.openalex.org/works?filter=funders.id:F4320306076&group_by=primary_topic.field.id&per_page=10
```

```json
[
  {"key": "https://openalex.org/fields/31", "key_display_name": "Physics and Astronomy", "count": 348213},
  {"key": "https://openalex.org/fields/22", "key_display_name": "Engineering", "count": 259302},
  {"key": "https://openalex.org/fields/17", "key_display_name": "Computer Science", "count": 234903},
  {"key": "https://openalex.org/fields/13", "key_display_name": "Biochemistry, Genetics and Molecular Biology", "count": 184358},
  {"key": "https://openalex.org/fields/26", "key_display_name": "Mathematics", "count": 162699}
]
```

## Step 3: Track output over time

Group by year to see overall funding trends:

```bash
https://api.openalex.org/works?filter=funders.id:F4320306076,publication_year:2015-2025&group_by=publication_year
```

```json
[
  {"key": "2015", "key_display_name": "2015", "count": 87737},
  {"key": "2018", "key_display_name": "2018", "count": 100054},
  {"key": "2021", "key_display_name": "2021", "count": 95807},
  {"key": "2023", "key_display_name": "2023", "count": 95818}
]
```

NSF-funded output grew from about 88K works in 2015 to about 100K in 2018, and has stayed between 92K and 100K a year since.

## Step 4: Detect shifting priorities

Run the same field breakdown for two time windows and compare the shares:

```bash
# Recent (2023–2025): 294,356 funded works
https://api.openalex.org/works?filter=funders.id:F4320306076,publication_year:2023-2025&group_by=primary_topic.field.id&per_page=30

# Historical (2015–2017): 278,255 funded works
https://api.openalex.org/works?filter=funders.id:F4320306076,publication_year:2015-2017&group_by=primary_topic.field.id&per_page=30
```

> **Note:**
> These shares count works, not dollars: a work doesn't say how much of a grant paid for it. They're still a strong signal of where a funder directs effort. Dollar amounts are on the [awards](/data/awards/#amount_usd).

Compare each field's share of total output across the two periods (`per_page=30` returns all 26 fields). The ten largest today:

<div style="display: flex; justify-content: center;">
<table style="width: auto; border-left: 3px solid var(--primary); padding-left: 1rem;">
  <thead>
    <tr><th>Field</th><th style="text-align: right;">2015–17</th><th style="text-align: right;">2023–25</th><th style="text-align: right;">Change</th></tr>
  </thead>
  <tbody>
    <tr><td>Computer Science</td><td style="text-align: right;">10.4%</td><td style="text-align: right;">14.9%</td><td style="text-align: right;">+4.5%</td></tr>
    <tr><td>Physics and Astronomy</td><td style="text-align: right;">13.7%</td><td style="text-align: right;">14.4%</td><td style="text-align: right;">+0.7%</td></tr>
    <tr><td>Engineering</td><td style="text-align: right;">13.4%</td><td style="text-align: right;">11.7%</td><td style="text-align: right;">-1.7%</td></tr>
    <tr><td>Biochemistry / Mol. Bio.</td><td style="text-align: right;">7.8%</td><td style="text-align: right;">7.2%</td><td style="text-align: right;">-0.7%</td></tr>
    <tr><td>Mathematics</td><td style="text-align: right;">5.9%</td><td style="text-align: right;">6.9%</td><td style="text-align: right;">+1.1%</td></tr>
    <tr><td>Environmental Science</td><td style="text-align: right;">6.5%</td><td style="text-align: right;">5.9%</td><td style="text-align: right;">-0.6%</td></tr>
    <tr><td>Earth and Planetary Sciences</td><td style="text-align: right;">6.6%</td><td style="text-align: right;">5.7%</td><td style="text-align: right;">-0.9%</td></tr>
    <tr><td>Materials Science</td><td style="text-align: right;">8.2%</td><td style="text-align: right;">5.5%</td><td style="text-align: right;">-2.7%</td></tr>
    <tr><td>Social Sciences</td><td style="text-align: right;">3.7%</td><td style="text-align: right;">5.2%</td><td style="text-align: right;">+1.5%</td></tr>
    <tr><td>Medicine</td><td style="text-align: right;">3.5%</td><td style="text-align: right;">4.4%</td><td style="text-align: right;">+0.8%</td></tr>
  </tbody>
</table>
</div>

Computer Science grew the most, from 10.4% to 14.9% of NSF-funded works, and is now the largest field. Social Sciences and Mathematics also gained share, while Materials Science and Engineering lost the most.

## Step 5: Find the top institutions

Drill into a specific field to see which institutions' authors publish the most funded work:

```bash
https://api.openalex.org/works?filter=funders.id:F4320306076,primary_topic.field.id:22&group_by=authorships.institutions.id&per_page=5
```

```json
[
  {"key": "https://openalex.org/I130701444", "key_display_name": "Georgia Institute of Technology", "count": 7204},
  {"key": "https://openalex.org/I27837315", "key_display_name": "University of Michigan", "count": 6479},
  {"key": "https://openalex.org/I63966007", "key_display_name": "Massachusetts Institute of Technology", "count": 6372},
  {"key": "https://openalex.org/I157725225", "key_display_name": "University of Illinois Urbana-Champaign", "count": 6041},
  {"key": "https://openalex.org/I219193219", "key_display_name": "Purdue University West Lafayette", "count": 5431}
]
```

This counts every institution on a paper, co-authors' included. To rank institutions by the number of grants they received, group the funder's awards instead:

```bash
https://api.openalex.org/awards?filter=funder.id:F4320306076&group_by=institution_awarded.id&per_page=5
```

## Full script

This script maps any funder's portfolio and shows how each field's share shifted.

```python
import requests

BASE = "https://api.openalex.org"
FUNDER = "F4320306076"  # NSF

def api(endpoint, params):
    return requests.get(f"{BASE}/{endpoint}", params=params).json()

# Portfolio by field — recent vs. historical
recent = api("works", {
    "filter": f"funders.id:{FUNDER},publication_year:2023-2025",
    "group_by": "primary_topic.field.id",
    "per_page": 30,
})
historical = api("works", {
    "filter": f"funders.id:{FUNDER},publication_year:2015-2017",
    "group_by": "primary_topic.field.id",
    "per_page": 30,
})

recent_total = recent["meta"]["count"]
historical_total = historical["meta"]["count"]

recent_shares = {g["key_display_name"]: g["count"] / recent_total
                 for g in recent["group_by"]}
historical_shares = {g["key_display_name"]: g["count"] / historical_total
                     for g in historical["group_by"]}

all_fields = sorted(set(recent_shares) | set(historical_shares),
                    key=lambda f: recent_shares.get(f, 0), reverse=True)

print(f"{'Field':<45} {'2015–17':>8} {'2023–25':>8} {'Change':>8}")
print("-" * 71)
for field in all_fields:
    old = historical_shares.get(field, 0)
    new = recent_shares.get(field, 0)
    delta = new - old
    sign = "+" if delta > 0 else ""
    print(f"  {field:<43} {old:>7.1%} {new:>7.1%} {sign}{delta:>6.1%}")
```
