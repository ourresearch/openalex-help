---
title: "Journals You Cite"
updated: 2026-12-12
subtitle: "Walk your researchers' reference lists to see which journals they cite the most."
description: "Map the journals your researchers reference most by walking their citation lists"
tags: ["recipes","api"]
source_id: "guides/recipe-cited-journals"
source_url: "https://developers.openalex.org/guides/recipe-cited-journals"
source_updated: "2026-02-23"
card: "No single API call answers this — cursor paging and batching build the picture, for ~3¢."
---
There's no single API call that answers "which journals does institution X cite most?" — the `referenced_works` field on each work contains outgoing citations as raw IDs, not journal names. But with cursor paging and batching, you can build the full picture. We'll use the Santa Fe Institute (474 works in 2024) as the example. (~3¢)

You need a free [API key](/api/authentication/): cursor paging past the first page is refused without one ("API key required for cursor paging"). The script reads it from the `OPENALEX_API_KEY` environment variable.

## The approach

1. Cursor through your institution's works, collecting every `referenced_works` ID (with duplicates — if 5 papers cite the same work, that's 5 references)
2. Batch-fetch the *unique* IDs to build a work-to-journal lookup
3. Count journals against the full reference list

## Step 1: Collect referenced work IDs

Page through works with `select=id,referenced_works` to minimize payload:

```bash
https://api.openalex.org/works?filter=authorships.institutions.id:I1308548392,publication_year:2024&select=id,referenced_works&per_page=100&cursor=*
```

Each work's `referenced_works` is an array of OpenAlex IDs:

```json
{
  "id": "https://openalex.org/W4392028279",
  "referenced_works": [
    "https://openalex.org/W1583139675",
    "https://openalex.org/W2001771035",
    "https://openalex.org/W2025849425"
  ]
}
```

Follow `meta.next_cursor` until it returns `null` — for 474 works that's 5 pages. Send your key (`&api_key=...`) on every page after the first.

## Step 2: Batch and count by journal

Batch-fetch the *unique* IDs with `select=id,primary_location` to build a lookup from work ID to journal:

```bash
https://api.openalex.org/works?filter=openalex:W1583139675|W2001771035|W2025849425|...&select=id,primary_location&per_page=100
```

Then iterate over the full (non-deduplicated) reference list, look up each work's journal, and count.

## Full script

```python
import os
import requests
from collections import Counter

BASE = "https://api.openalex.org"
API_KEY = os.environ["OPENALEX_API_KEY"]  # required for cursor paging past page 1
INST = "I1308548392"  # Santa Fe Institute
YEARS = "2024"

def api(endpoint, params):
    r = requests.get(f"{BASE}/{endpoint}", params={**params, "api_key": API_KEY})
    r.raise_for_status()
    return r.json()

# Step 1: collect ALL referenced work IDs (keeping duplicates)
all_refs = []
cursor = "*"
while cursor:
    resp = api("works", {
        "filter": f"authorships.institutions.id:{INST},publication_year:{YEARS}",
        "select": "id,referenced_works",
        "per_page": 100,
        "cursor": cursor,
    })
    for work in resp["results"]:
        for ref in work.get("referenced_works", []):
            all_refs.append(ref.split("/")[-1])
    cursor = resp["meta"].get("next_cursor")

unique_refs = list(set(all_refs))
print(f"{len(all_refs)} total references, {len(unique_refs)} unique works")

# Step 2: build work → journal lookup (fetch unique IDs only)
work_to_journal = {}
for i in range(0, len(unique_refs), 100):
    batch = "|".join(unique_refs[i:i+100])
    results = api("works", {
        "filter": f"openalex:{batch}",
        "select": "id,primary_location",
        "per_page": 100,
    })["results"]
    for w in results:
        loc = w.get("primary_location") or {}
        source = (loc.get("source") or {}).get("display_name")
        if source:
            work_to_journal[w["id"].split("/")[-1]] = source

# Step 3: count journals against the FULL reference list (with duplicates)
journal_counts = Counter()
for ref_id in all_refs:
    journal = work_to_journal.get(ref_id)
    if journal:
        journal_counts[journal] += 1

print(f"\n{'Journal':<55} {'Refs':>5}")
print("-" * 62)
for journal, count in journal_counts.most_common(15):
    print(f"  {journal:<53} {count:>5}")
```

## Example results

Top sources cited by Santa Fe Institute authors in 2024, from the full script (run 12 December 2026): 474 works carrying 29,343 references to 25,796 distinct works.

<div style="display: flex; justify-content: center;">
<table style="width: auto; border-left: 3px solid var(--primary); padding-left: 1rem;">
  <thead>
    <tr><th>Source</th><th style="text-align: right;">References</th></tr>
  </thead>
  <tbody>
    <tr><td>Proceedings of the National Academy of Sciences</td><td style="text-align: right;">1,148</td></tr>
    <tr><td>Nature</td><td style="text-align: right;">755</td></tr>
    <tr><td>Science</td><td style="text-align: right;">748</td></tr>
    <tr><td>Nature Communications</td><td style="text-align: right;">427</td></tr>
    <tr><td>PLoS ONE</td><td style="text-align: right;">384</td></tr>
    <tr><td>Physical Review Letters</td><td style="text-align: right;">329</td></tr>
    <tr><td>Scientific Reports</td><td style="text-align: right;">279</td></tr>
    <tr><td>arXiv</td><td style="text-align: right;">261</td></tr>
    <tr><td>Cambridge University Press eBooks</td><td style="text-align: right;">253</td></tr>
    <tr><td>Ecology Letters</td><td style="text-align: right;">238</td></tr>
  </tbody>
</table>
</div>

Your numbers will drift a little as works and references are added. The interdisciplinary spread (PNAS, Nature and Science alongside physics and ecology journals) is characteristic of SFI's research. The list counts sources, not only journals: preprint servers (arXiv) and book collections (Cambridge University Press eBooks) show up too; filter on the source's `type` if you want journals alone.

> **Note:**
> This recipe requires many API calls — roughly one per 100 distinct referenced works. SFI's 474 works took 5 pages plus 258 batches, about 263 calls and 3¢. Your free [API key](/api/authentication/) is required for the cursor paging, and it raises your daily credit budget to 10× the keyless budget. A brief `time.sleep(0.1)` between batches is optional politeness to the API, not a rate-limit tool: limits are daily credit budgets, so sleeping doesn't stretch them.
