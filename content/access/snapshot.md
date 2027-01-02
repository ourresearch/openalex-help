---
title: "Snapshot"
updated: 2027-01-01
description: "The complete OpenAlex database as downloadable files — formats, S3 bucket layout, manifests, size, how it differs from the API, and how to access it (free public bucket + paid daily snapshot)."
tags: ["downloads"]
source_id: "download/snapshot-format"
source_url: "https://developers.openalex.org/download/snapshot-format"
source_updated: "2026-08-05"
---
The snapshot is the complete OpenAlex database as downloadable files. It's stored in [Amazon S3](https://aws.amazon.com/s3/) in the [`openalex`](https://openalex.s3.amazonaws.com/browse.html) bucket, under the `data/` prefix — free to download, no AWS account needed (see [Access & authentication](#access--authentication) below). For step-by-step download commands, see the [download recipe](/tutorials/download-the-snapshot/).

## Two formats

The snapshot is published in two formats, each a complete copy of the same data:

| Format | Compression | One record per | Prefix |
|--------|-------------|----------------|--------|
| [JSON Lines](https://jsonlines.org/) | gzip (`.gz`) | line | `/data/jsonl/` |
| [Apache Parquet](https://parquet.apache.org/) | snappy (`.parquet`) | row | `/data/parquet/` |

## Size

Check the current size before downloading — it changes with every release. As of the 14 October 2026 release, each format holds about **586 million records**:

| | Compressed size |
|---|---|
| JSON Lines (`/data/jsonl/`) | ~755 GB (works alone: ~675 GB) |
| Parquet (`/data/parquet/`) | ~800 GB |

The January 2027 release adds the `references` folder: in the daily snapshot of 12 December 2026 it was about 283 GB of JSON Lines and 410 GB of Parquet.

Decompressed, the JSON Lines data runs to several terabytes. The two formats are separate complete copies, so downloading both roughly doubles the transfer — most users want [a single format prefix](/tutorials/download-the-snapshot/#download-a-single-format-or-entity-type). Live totals are always in each format's `manifest.json` (`content_length`, per entity and overall).

## Bucket structure

The bucket root holds the license and release notes; the data lives under `data/`, with one folder per entity type under each format prefix, plus a combined `manifest.json`:

```
s3://openalex/
├── LICENSE.txt
├── RELEASE_NOTES.txt          # what changed in each release
├── browse.html                # in-browser bucket explorer
├── legacy-data/               # pre-2026 flat layout + merged_ids/ (frozen, not updated)
└── data/
    ├── jsonl/
    │   ├── manifest.json      # all entities, this format
    │   ├── works/
    │   │   ├── manifest.json  # works only
    │   │   ├── deleted_ids.csv.gz  # works deletion log (gzip CSV)
    │   │   └── updated_date=2026-06-24/
    │   │       ├── part_0000.gz
    │   │       └── part_0001.gz
    │   ├── authors/
    │   └── ...
    └── parquet/
        ├── manifest.json
        ├── works/
        │   ├── manifest.json
        │   ├── deleted_ids.csv.gz
        │   └── updated_date=2026-06-24/
        │       ├── part_0000.parquet
        │       └── part_0001.parquet
        └── ...
```

The entity folders under each format are:

| Core entities | Topic hierarchy | Lookup / aggregation entities |
|---------------|-----------------|-------------------------------|
| `works`, `references` | `topics` | `keywords`, `concepts` |
| `authors` | `subfields` | `continents`, `countries` |
| `institutions` | `fields` | `institution-types`, `source-types`, `work-types` |
| `sources` | `domains` | `languages`, `licenses`, `sdgs` |
| `publishers`, `funders`, `awards` | | |

You can browse the bucket at [openalex.s3.amazonaws.com/browse.html](https://openalex.s3.amazonaws.com/browse.html#data/).

Records are partitioned by `updated_date`: each partition holds the records that **last changed** on that date, in part files (`part_0000.*`, `part_0001.*`, …) of up to 400,000 records each (a keywords file can hold more). This is what makes incremental updates cheap — see [Sync](/access/sync/) for how partitions move between releases and how to keep a copy current.

The works folder additionally carries `deleted_ids.csv.gz`, a gzip-compressed log of deleted work IDs and their deletion dates; see [Deletions and merged entities](/access/sync/#deletions-and-merged-entities) for the format, its size, and how to apply it. Works is the first entity type with a deletion log; it ships in every [daily snapshot](#the-daily-snapshot-bucket-member-and-partner) (since 2026-08-15) and has been in this public bucket since the 2026-09-23 release.

The `references` folder holds each work's full reference list, one record per work that has one: `id` and `references`, the same as the API's [`/works/{id}/references`](/data/works/references/). Its `updated_date` partitions are the date a work's list last changed, which can differ from the work's own `updated_date`, and its lists run one day behind the works. It ships in every daily snapshot from 2026-11-26 and reaches this public bucket with the next quarterly release.

The works, authors, sources and institutions folders carry `merged_ids.csv.gz`, every merged-away ID with the ID it now resolves to — see [Merged IDs](/access/sync/#merged-ids-merged_idscsvgz). It ships in every daily snapshot from 2026-10-27 (institutions from 2026-11-17) and reaches this public bucket with the next quarterly release.

> **Note:**
> Pre-2026 snapshots used a flat `data/{entity}/` layout (JSON Lines only) with no `jsonl/`/`parquet/` split. That older layout, along with the `merged_ids/` directory, is preserved under the `legacy-data/` prefix.

## The manifest files

Every format has a combined `manifest.json` listing all data files across all entities (`/data/{format}/manifest.json`), and every entity has its own (`/data/{format}/{entity}/manifest.json`). The manifest is written after all data files are uploaded: **if the manifest is present, the data files for that format are complete.** In the daily snapshot, the `merged_ids.csv.gz` files come a few minutes after the manifest (up to about 10), so fetch them 15 minutes after the manifest appears, or check that their timestamp is that day's.

A per-entity manifest looks like this:

```json
{
  "date": "2026-06-25",
  "format": "jsonl",
  "entity": "works",
  "record_count": 510372821,
  "content_length": 665688383258,
  "files": [
    {
      "url": "s3://openalex/data/jsonl/works/updated_date=2026-06-24/part_0000.gz",
      "meta": { "content_length": 936733, "record_count": 499 }
    }
  ]
}
```

The combined manifest has the same shape but nests one entry per entity under an `entities` array, with a top-level `meta` carrying the totals. The manifest drives the [incremental-update workflow](/access/sync/#keeping-in-sync-with-openalex).

## Entity schemas

Each record is a complete entity object in the same shape the API returns — the field dictionaries on the [Entities](/data/) tab apply directly:

  - **[Works](/data/works/)** · **[Authors](/data/authors/)** · **[Sources](/data/sources/)** · **[Institutions](/data/institutions/)** · **[Topics](/data/topics/)** · **[Publishers](/data/publishers/)**

## Reading the JSONL files

Each data file is [JSON Lines](https://jsonlines.org/) (JSONL): every line is one JSON object representing a single record. Because the decompressed snapshot runs to terabytes, this lets you process one record at a time without loading a whole file into memory. The catch: a JSONL file *as a whole* isn't valid JSON, so tools expecting one big JSON document choke on it. Treat each **line**, not the file, as the JSON object.

Read gzipped part files directly, one line at a time — in Python:

```python
import gzip, json

with gzip.open("part_0000.gz", "rt") as f:
    for line in f:
        work = json.loads(line)
        print(work["id"], work["display_name"])
```

…or in R with `jsonlite` and `gzfile`. From there, load records into pandas, DuckDB, or whatever suits. DuckDB can query `.gz` JSONL directly (`read_json_auto('part_*.gz')`) — and if you'd rather skip JSONL entirely, the snapshot's [Parquet copy](#two-formats) loads straight into DuckDB, Spark, or BigQuery.

## How the snapshot differs from the API

People often compare counts or fields between their snapshot copy and the live API and worry when they differ. The known, expected differences:

| Difference | Why |
|---|---|
| **Works count: snapshot vs API default** | The snapshot contains **every** work: the [expansion (XPAC) corpus](/data/works/corpus/), [components of other works](/data/works/corpus/#components-of-other-works-are-left-out-too) and [pulled works](/data/works/pulled/) included. The API's default view leaves out all three: on 12 December 2026 that was about 300M works by default against about 450M in the snapshot. To match the snapshot's total, ask for `corpus=all&include_parts=true&include_pulled=true` ([live count](https://api.openalex.org/works?corpus=all&include_parts=true&include_pulled=true)). To reproduce the API's default view from the snapshot, drop the works with [`is_xpac`](/data/works/attributes/#is_xpac) `true`, the works with [`is_pulled`](/data/works/attributes/#is_pulled) `true`, and the components described in the components row below. |
| **Freshness** | The snapshot is a point-in-time release (quarterly for the free public snapshot, on the second Wednesday of January, April, July and October, see [release dates](/access/sync/#public-release-dates); daily on the [Member+ and Partner plans](/access/pricing/#free-data-paid-services)); the API updates continuously. Counts and records drift between releases; see [Sync](/access/sync/). |
| **`content_urls` is absent** | It's generated at serve time, API-only. The snapshot has [`has_content`](/data/works/attributes/#has_content); build download URLs via the [content archive](/access/fulltext/) with work IDs. |
| **`cited_by_api_url` is API-only** | The API builds it from the work's ID when it serves the work. In the snapshot, build it yourself: `https://api.openalex.org/works?filter=cites:` followed by the short ID (for example `W2741809807`). |
| **Pulled works are in the snapshot** | The API's default view has left out [pulled works](/data/works/pulled/) (retracted, withdrawn or removed) since 19 November 2026; the snapshot holds them, marked `is_pulled: true` (about 145,000 on 12 December 2026). Daily snapshots carry `is_pulled`; public releases carry it from January 2027 (the release of 14 October 2026 has no such field). |
| **Components and data-series records are in the snapshot** | The API's default view leaves out [components of other works](/data/works/corpus/#components-of-other-works-are-left-out-too) (a figure, a data file, a book's front matter) and single records of a data series; the snapshot holds them. In daily snapshots from 7 December 2026 and public releases from January 2027, to leave them out yourself, drop works whose `parent_works` has a `component` or `data-series` link and no `subwork` link; the counts on authors, institutions and sources in those snapshots already leave them out. |
| **`is_traditional` is API-only** | The API derives it from the work's [`type`](/data/works/attributes/#is_traditional) when it serves the work. In the snapshot, compute it from `type` with the lists on [Work types](/data/work-types/#traditional-and-other-works). |
| **`authors_count` and `locations[].provenance` are snapshot-only** | Two extra fields: `authors_count` is the number of authorships (up to 5,000), and `provenance` says which pipeline delivered each location, with the same values as on [`/locations` rows](/data/locations/#extra-attributes-on-locations-rows). |
| **Releases before 27 October 2026: bare location ids, empty `best_oa_location` objects** | Snapshots written before 27 October 2026, including the public release of 14 October 2026, hold each location's [`id`](/data/locations/#id) without its namespace (`10.7717/peerj.4375`, not `doi:10.7717/peerj.4375`), and give every work with no open copy a `best_oa_location` object whose fields are all null instead of `null`. Daily snapshots from 27 October 2026 and public releases from January 2027 match the API. In an older file, treat an all-null `best_oa_location` as `null`. |
| **Books' `ids.isbn` in Parquet is a JSON string** | `ids` is a map of strings in the Parquet files, so `ids['isbn']` holds a book's [ISBN list](/data/works/attributes/#ids) as a JSON array string (`'["9781402071935","9781461511656"]'`); parse it. The JSON Lines files carry the list, as the API does. In daily snapshots from 10 December 2026 and public releases from January 2027. |
| **Dates and one location flag are written differently** | Works' `updated_date` and `created_date` carry milliseconds and a `Z` in the snapshot (`2026-12-12T07:42:16.572Z`) and microseconds with no offset in the API (`2026-12-12T07:42:16.572039`); both are UTC. A location's `source.is_suspected_hijacked` is `null` in the snapshot where the API gives `false`. |
| **The public release of 14 October 2026 lacks newer fields** | It was written before these fields reached the API. Works: `alternate_titles`, `child_works_count`, `ids.arxiv`, `is_pulled`, `lineage`, `parent_works`, `publication_date_precision`, `pull_notice_works`, `reviewed_by_count` (it also still has `volume`, since removed from the API). Authors: `type`, `is_claimed`. Institutions: `works_count_with_children`, `works_count_with_children_and_predecessors`. Sources: `is_suspected_hijacked`. Daily snapshots have them all; the public bucket gets them with the January 2027 release. |
| **Some works have `abstract_inverted_index: null`** | Not every work has an abstract (availability and publisher restrictions) — same as the API. |
| **Other entities: a few fields differ** | **Authors:** `x_concepts[].count` and `sources` are snapshot-only; `block_key` is API-only. **Institutions:** [`international`](/data/institutions/#international) (an empty object today) is API-only. **Publishers:** `ror_id` and `wikidata_id` are snapshot-only. **Countries:** `continent_id` is snapshot-only: an internal number from 1 to 7 that links a country to its continent in our own tables (1 Africa, 2 Antarctica, 3 Asia, 4 Europe, 5 North America, 6 Oceania, 7 South America). It always names the same continent as [`continent.id`](/data/countries/#continent), so use that instead (`https://openalex.org/continents/Q46` for Europe): it is the [continent's OpenAlex ID](/data/continents/#id), the one the API serves, while `continent_id` is not an OpenAlex ID and no endpoint takes it. `numeric` (the ISO 3166-1 numeric code, `276` for Germany) and `full_name` (the formal name, `the Federal Republic of Germany`; blank for some countries) are snapshot-only too, and so are `wikidata_url` and `wikipedia_url`, copies of `ids.wikidata` and `ids.wikipedia`. **Continents:** `wikidata_id` (`Q15`, the same as `ids.wikidata`), `wikidata_url` and `wikipedia_url` are snapshot-only. **Institution types and source types:** `description` is API-only. **Funders:** `ids.crossref` is a number in the snapshot and a string in the API; `ids.doi` is the bare DOI in the snapshot (`10.13039/100000001`) and a URL in the API (`https://doi.org/10.13039/100000001`); [`works_api_url`](/data/funders/#works_api_url) and [`awards_api_url`](/data/funders/#awards_api_url) are API-only. **Awards:** the funder's ROR ID is `funder.ror_id` in the snapshot and `funder.ror` in the API; `funder.doi` is the bare DOI in the snapshot (`10.13039/501100000780`) and a URL in the API (`https://doi.org/10.13039/501100000780`); an award's own `doi` is written in the snapshot as its source gave it (`10.61686/lqrue74902`, `http://dx.doi.org/10.52926/jpmjpr2106` or a `https://doi.org/` URL) and the API always serves the `https://doi.org/` URL. The `*_full` columns are snapshot-only: copies the API keeps for its filters and never serves. Use the plain column beside each one, except where the plain list stops at 100: `sub_awards_full` holds every [sub-award](/data/awards/#sub_awards) (as many as [`sub_awards_count`](/data/awards/#sub_awards_count); 268 awards had more than 100 on 28 December 2026), and `recipients_full` every [recipient organization](/data/awards/#recipients) (32 awards had more than 100). `primary_topic_full`, `topics_full`, `institution_awarded_full`, `parent_awards_full`, `recipient_countries_full` and `recipient_regions_full` hold the same as the column without `_full`. `investigators_full` lists everyone on the award: the lead and co-lead first, then [`investigators`](/data/awards/#investigators). The public release of 14 October 2026 has the first five pairs (`primary_topic`, `topics`, `institution_awarded`, `parent_awards`, `sub_awards`); the others come with the January 2027 release. Both columns of each pair stay; a removal would be announced to the users group a week ahead. An empty list is `[]` in the snapshot where the API gives `null` (for example authors' `last_known_institutions`, publishers' `country_codes`). |
| **No n-grams** | The old n-grams dataset is retired and was never part of this snapshot layout. |

Otherwise the daily snapshot's work schema matches the API's — including `fwci`, `topics`, `citation_normalized_percentile`, and `is_xpac`. The snapshot has each night's exact `fwci` and percentiles; the API's are within 1% of them ([how fresh](/data/works/attributes/#fwci)).

## Access & authentication

Bulk data lives in several buckets with different access rules. This is the map:

| What | Where | Auth |
|---|---|---|
| Public snapshot (this page) | `s3://openalex` (S3, `data/` prefix) | **None** — free, anonymous |
| [Daily snapshot](/access/sync/#the-daily-snapshot-member-and-partner) (Member+ and Partner) | `s3://openalex-snapshots` (staging bucket, dated folders under `full/`) | API key via `credential_process` |
| [Content archive](/access/fulltext/) per-file | `content.openalex.org/works/...` | API key ($0.01/file) |
| Content archive full sync ([PDF sync service](/access/fulltext/#option-3-pdf-sync-service-any-number-of-files)) | Cloudflare R2 (S3-compatible) | Read-only R2 credentials issued by us, valid for your subscription year |

### The public snapshot bucket: free, no account

The `openalex` bucket is free to download and needs **no AWS account**. Use the AWS CLI with `--no-sign-request` for anonymous access:

```bash
aws s3 sync "s3://openalex/data/jsonl" "openalex-snapshot/data/jsonl" --no-sign-request
```

You can also browse it in a browser: [openalex.s3.amazonaws.com/browse.html](https://openalex.s3.amazonaws.com/browse.html). Many thanks to the [AWS Open Data program](https://aws.amazon.com/opendata/), which covers the data-transfer fees (about $70 per download) so users don't have to.

<a id="the-daily-snapshot-bucket-paid-plans"></a>

### The daily snapshot bucket (Member+ and Partner)

The daily snapshot is the main way to keep up to date with OpenAlex. Member+ and Partner subscribers get a full snapshot rebuilt **every day**, published to dated folders in the `openalex-snapshots` staging bucket in both formats. Access is via your OpenAlex API key, exchanged automatically for temporary AWS credentials.

Each day's folder under `full/` is kept for 30 days. Older copies stay in the same bucket, in cold storage: your credentials can list them, and when you need one, [support@openalex.org](mailto:support@openalex.org) restores it within two days. `archive/weekly/` holds each Sunday's snapshot for six months, `archive/monthly/` the snapshot of the 1st of each month for three years, and `archive/yearly/` copies kept with no end date ([more](/access/sync/#point-in-time-and-reproducibility)).

Add this to `~/.aws/config` (replace `YOUR_KEY` with your API key):

```ini
[profile openalex]
credential_process = curl -sf -X POST "https://api.openalex.org/snapshots/credentials?api_key=YOUR_KEY"
```

The AWS CLI fetches and refreshes credentials automatically. Then:

```bash
aws s3 ls s3://openalex-snapshots/full/ --profile openalex
aws s3 sync s3://openalex-snapshots/full/YYYY-MM-DD/jsonl/ ./openalex-snapshot-jsonl --profile openalex   # pick a dated folder from the ls above
```

See [Sync](/access/sync/#the-daily-snapshot-member-and-partner) for what the daily snapshot is and the sync workflows it enables.

If you update your copy from the new `updated_date` partitions, refresh the citation metrics separately: `fwci`, the percentile `value` and `cited_by_percentile_year` change without moving `updated_date`, so new partitions don't carry those changes. Each day's folder has every work's exact values; reading just those columns from the Parquet copy takes about 6 GB a day ([how](/access/sync/#keeping-fwci-and-the-percentiles-current)).

### Content archive

Per-file downloads use your API key directly ($0.01/file): `https://content.openalex.org/works/W2741809807.pdf?api_key=YOUR_KEY`. For full-archive sync, the **PDF sync service** (an add-on to the [Member+ or Partner plan](/access/pricing/#the-pdf-sync-add-on)) gives you read-only Cloudflare R2 credentials that last for your subscription year, so you can sync the complete archive and keep receiving new files as they arrive. Details on the [content archive page](/access/fulltext/).

### Where's my API key?

Sign up free at [openalex.org](https://openalex.org/signup) and find your key in [Settings → API key](https://openalex.org/me/api). See [API authentication](/api/authentication/) for how keys, credits, and plans work.

### Common access problems

| Symptom | Likely cause & fix |
|---|---|
| `AccessDenied` / `403` on `s3://openalex` | You're making a *signed* request with your own AWS credentials. Add `--no-sign-request`. |
| `credential_process` errors for the staging bucket | Test the curl command by itself — if it returns nothing, the API key is wrong or your plan doesn't include the daily snapshot. `curl` must be on the PATH the AWS CLI uses. |
| Sync re-downloads or duplicates records | Re-syncing into an old copy without `--delete`; see [Sync](/access/sync/). |
| Download is slow or flaky | Each format is about 750–800 GB — use `aws s3 sync` (it parallelizes and resumes) rather than single `cp` streams, and re-run it to pick up where it left off. |

Still stuck? [Contact support](https://openalex.org/contact) with the exact command and error.

## Related pages

- [Sync](/access/sync/) — release cadence, partition semantics, deletions & merged entities
- [Download to your machine](/tutorials/download-the-snapshot/) — step-by-step recipe
