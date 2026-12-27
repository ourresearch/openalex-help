---
title: "Fulltext"
updated: 2026-12-27
description: "OpenAlex's cached full text — PDFs and Grobid TEI XML for 70M+ open-access works, linked from every work via content_urls — and how to download it at any scale, from one file to the whole archive."
tags: ["downloads"]
source_id: "download/full-text-pdfs"
source_url: "https://developers.openalex.org/download/full-text-pdfs"
source_updated: "2026-06-24"
---
OpenAlex keeps its own cached copy of the full text for more than 70 million open-access works, as PDF and as machine-readable TEI XML parsed by [Grobid](https://github.com/kermitt2/grobid). Every work that has one links to it directly: [`has_content`](/data/works/attributes/#has_content) says which formats exist, and [`content_urls`](/data/works/attributes/#content_urls) holds the download links, served from the **content API** at `content.openalex.org`. Any API key works, including a free one; downloads are metered against your daily usage like any other call, and the free allowance covers a decent batch every day (see [Example costs](/access/example-costs/)).

From there it's a question of scale: one file at a time from the API, a few million with the CLI, or, with the PDF sync service, the whole archive, each day's new files, or any file on demand, straight from our buckets.

| Format | Files | Size |
|--------|-------|------|
| PDF | ~92M | ~155 TB |
| TEI XML | ~90M | ~2 TB |

Those files belong to about 82 million works, counted in the [manifest](#the-manifest-for-archive-sync) on 12 December 2026: some works have a file for each of several locations. About 71 million of the works are in the API's default view ([live count](https://api.openalex.org/works?filter=has_content.pdf:true)); the rest are expansion works, components of other works and pulled works ([why](/data/works/corpus/)).

## Download options

### Option 1: API (up to ~10K files)

Download files one at a time from the content API. Each download is metered against your API usage ([Example costs](/access/example-costs/)). A `HEAD` request (the file's size and type, no bytes) is free.

```
https://content.openalex.org/works/{work_id}.pdf?api_key=YOUR_KEY
```

| Extension | Format |
|-----------|--------|
| `.pdf` | PDF (default) |
| `.grobid-xml` | TEI XML |

```bash PDF
curl "https://content.openalex.org/works/W3038568908.pdf?api_key=YOUR_KEY"
```

```bash TEI XML
curl --compressed "https://content.openalex.org/works/W3038568908.grobid-xml?api_key=YOUR_KEY"
```

TEI XML is served as `Content-Type: application/xml`. A client that accepts gzip (`curl --compressed`, `requests`, `httpx`, `fetch`, browsers) gets it gzip-compressed and decodes it for you; plain `curl` gets plain XML. Either way you end up with the XML, no gunzip needed. The files in the bucket are stored gzip-compressed (`.xml.gz`), so gunzip those.

**Finding downloadable works:**

Use the `has_content` filter to find works with available content:

```bash
# Works with PDFs from 2024
https://api.openalex.org/works?filter=has_content.pdf:true,publication_year:2024

# CC-BY works with PDFs
https://api.openalex.org/works?filter=has_content.pdf:true,best_oa_location.license:cc-by
```

You can also check the `content_urls` field on any work object to see if content is available.

A free API key's daily allowance covers a batch of downloads every day (how many: [Example costs](/access/example-costs/#what-your-free-daily-budget-buys)). Good for research projects, building small corpora, or sampling.

### Option 2: OpenAlex CLI (up to a few million files)

For larger downloads, use the [OpenAlex CLI](/access/cli/). It handles parallel downloads, retries, checkpointing, and resume automatically.

```bash
pip install openalex-official
```

**Download PDFs for a specific topic:**

```bash
openalex download \
  --api-key YOUR_KEY \
  --output ./climate-pdfs \
  --filter "topics.id:T10325,has_content.pdf:true" \
  --content pdf
```

**Download works with Creative Commons licenses:**

```bash
openalex download \
  --api-key YOUR_KEY \
  --output ./cc-pdfs \
  --filter "best_oa_location.license:cc-by,has_content.pdf:true" \
  --content pdf
```

**Download metadata + PDFs + TEI XML:**

```bash
openalex download \
  --api-key YOUR_KEY \
  --output ./my-corpus \
  --filter "topics.id:T10325,has_content.pdf:true" \
  --content pdf,xml
```

Standard [usage rates](/access/example-costs/) apply per file; the accompanying metadata list calls are nearly free. Throughput is bandwidth-bound (PDFs average ~1.7 MB): expect roughly 20,000–50,000 files per hour on a fast home connection, several times that from a cloud VM — so a million files is a day or two from the cloud, or a few days from home.

### Option 3: PDF sync service (any number of files)

<a id="option-3-complete-archive-sync"></a>

The **PDF sync service** gives you a read-only key to our storage buckets for your subscription year. You don't have to copy the whole archive: download everything, download each day's new files, or fetch files on demand. Files are on [Cloudflare R2](https://developers.cloudflare.com/r2/), which is S3-compatible: PDFs in `openalex-pdfs`, TEI XML in `openalex-grobid-xml`. The daily [manifest](#the-manifest-for-archive-sync) says which file belongs to which work.

PDF sync is sold as a paid **add-on to the [Member+](/access/member-plus/) or [Partner](/access/partner/) plan**: those plans include daily sync, and a new PDF is only usable with fresh metadata. What you're buying is the ongoing sync service, not the documents themselves (see [Pricing](/access/pricing/#the-pdf-sync-add-on) for the reasoning). [Contact sales](mailto:sales@openalex.org) to get started.

#### Set up

Save your key as an AWS CLI profile once, then download the manifest: one ~9 GB Parquet file, rebuilt daily from 03:30 UTC, so take it after 04:00 UTC. The examples read it with [DuckDB](https://duckdb.org).

```bash
aws configure set aws_access_key_id YOUR_KEY_ID --profile openalex
aws configure set aws_secret_access_key YOUR_SECRET --profile openalex
aws configure set region auto --profile openalex
aws configure set endpoint_url https://a452eddbbe06eb7d02f4879cee70d29c.r2.cloudflarestorage.com --profile openalex

aws s3 cp s3://openalex-pdfs/_manifest/content_index/manifest.parquet . --profile openalex
```

#### Full download

The buckets also hold files no work uses (about a third of the PDF bucket and over half of the XML bucket), so copy the files the manifest lists, not the whole bucket. [rclone](https://rclone.org) is fastest at this:

```bash
rclone config create openalex s3 provider=Cloudflare \
  access_key_id=YOUR_KEY_ID secret_access_key=YOUR_SECRET no_check_bucket=true \
  endpoint=https://a452eddbbe06eb7d02f4879cee70d29c.r2.cloudflarestorage.com

duckdb -c "COPY (SELECT DISTINCT pdf_uuid || '.pdf' FROM 'manifest.parquet' WHERE pdf_uuid IS NOT NULL) TO 'files.txt' (HEADER false, QUOTE '')"
rclone copy openalex:openalex-pdfs ./pdfs --files-from-raw files.txt --no-traverse --transfers 64 --checkers 64
```

That's ~155 TB of PDFs (every file the manifest lists, ~92M) and ~2 TB of XML: plan on a cloud VM with multi-gigabit networking and **1–2 weeks** at 1–2 Gbit/s (a home connection would take months). For one file per work instead (~82M), add `AND is_primary` to the `WHERE`. After that, download each day's new files.

#### New files each day

Each day after 04:00 UTC, download today's manifest, list the files that weren't in the last one you used, and copy them. The first time, the manifest from setup is the last one.

```bash
mv manifest.parquet manifest-last.parquet
aws s3 cp s3://openalex-pdfs/_manifest/content_index/manifest.parquet . --profile openalex
duckdb -c "COPY (SELECT pdf_uuid || '.pdf' FROM (SELECT pdf_uuid FROM 'manifest.parquet' EXCEPT SELECT pdf_uuid FROM 'manifest-last.parquet') WHERE pdf_uuid IS NOT NULL) TO 'files.txt' (HEADER false, QUOTE '')"
xargs -P 32 -I {} aws s3 cp s3://openalex-pdfs/{} pdfs/{} --profile openalex --only-show-errors < files.txt
```

That's 100,000 to 500,000 files a day across the archive; add a `WHERE` to the first `SELECT` to keep only the works you want. Don't find new files by `updated_date`: it dates the source record, not the file.

Files also leave the manifest: a damaged file we took out, or a file no location uses any more. To find them, swap the two manifests (`SELECT pdf_uuid FROM 'manifest-last.parquet' EXCEPT SELECT pdf_uuid FROM 'manifest.parquet'`), and delete those files from your copy if you keep only what we list.

#### Files on demand

Ask the content API for a work's file name with a `HEAD` request (it returns headers, not the file), then read that file from the bucket. Neither step is charged to your API key, and no manifest is needed:

```bash
curl -sI "https://content.openalex.org/works/W2741809807.pdf?api_key=YOUR_API_KEY" | grep -i x-openalex-file
# x-openalex-file: e7bccb03-4054-41c1-a37f-35ca93b822d1.pdf
aws s3 cp s3://openalex-pdfs/e7bccb03-4054-41c1-a37f-35ca93b822d1.pdf . --profile openalex
```

Each step takes under a second. For TEI XML, ask for `.grobid-xml` and read from `openalex-grobid-xml`.

For TEI XML in any of these, use `grobid_xml_id`, `.xml.gz` and the `openalex-grobid-xml` bucket.

## Mapping work IDs to files

Files in the archive bucket are named by UUID, not work ID. A work's PDF and its TEI XML are stored as **separate objects with different UUIDs** — the file names alone won't tell you which PDF and which XML belong to the same work:

```
openalex-pdfs/
├── 3a07228e-de2a-4c37-955d-b1411a498328.pdf
├── 7b12f4a1-8c9d-4e5f-a2b3-c4d5e6f7a8b9.pdf
└── ...

openalex-grobid-xml/
├── 5e6ea859-62f6-40ab-9f7e-6472aab3a19d.xml.gz
├── 523b7cb3-17f3-4e2f-b81c-867fd8802182.xml.gz
└── ...
```

### The manifest (for archive sync)

Use the **manifest** we publish in the `openalex-pdfs` bucket itself:

```
s3://openalex-pdfs/_manifest/content_index/
```

It's one Parquet file, `manifest.parquet`, regenerated in full once a day from 03:30 UTC (read it after 04:00 UTC, when the rebuild is done), that maps works to their file UUIDs. It lists every file a work uses (not the unused files in the buckets), one row per location, so a work can have several rows; filter on `is_primary` for one row per work.

| Column | Example | Object |
|--------|---------|--------|
| `openalex_id` | `W2741809807` | the OpenAlex work ID |
| `pdf_uuid` | `3a07228e-de2a-4c37-955d-b1411a498328` | `openalex-pdfs/{pdf_uuid}.pdf` |
| `grobid_xml_id` | `5e6ea859-62f6-40ab-9f7e-6472aab3a19d` | `openalex-grobid-xml/{grobid_xml_id}.xml.gz` |
| `native_id` | `10.1038/s41586-020-2649-2` | the location's DOI, repository (OAI-PMH) ID or MAG ID |
| `native_id_namespace` | `doi` | `doi`, `pmh` or `mag` (about 0.5% of rows, older Microsoft Academic Graph records) |
| `updated_date` | `2026-06-20` | when the location's source record last changed |
| `version` | `publishedVersion` | `publishedVersion`, `acceptedVersion` or `submittedVersion`, or empty when the source doesn't say (about 3.5% of rows, mostly DataCite DOIs such as Zenodo's, and the MAG rows) |
| `is_primary` | `true` | the one file per work the content endpoint serves |

UUIDs are stored without their file extension — append `.pdf` and `.xml.gz` to build the object keys. A row may have a PDF but no XML (GROBID can't parse every PDF), so `grobid_xml_id` is sometimes empty. A few rows (about 20,000) have XML but no PDF, so `pdf_uuid` can be empty too.

Query it directly with any Parquet reader — no need to load it into a database:

```python
import duckdb

# Look up one work
duckdb.sql("""
  SELECT * FROM 'manifest.parquet'
  WHERE openalex_id = 'W2741809807'
""")
```

The join is then entirely local, with no API calls:

1. Join `openalex_id` to your [works snapshot](/access/snapshot/) to attach metadata.
2. Join `pdf_uuid` / `grobid_xml_id` to your downloaded files to attach the PDF and TEI XML.

The file is replaced in full every day: download it again after 04:00 UTC.

### The content endpoint (for per-work fetches)

If you're fetching files one at a time through the [content API](#option-1-api-up-to-10k-files) rather than syncing the bucket, you don't deal with UUIDs at all — the endpoint resolves the work ID to the underlying object server-side:

```
https://content.openalex.org/works/{work_id}.pdf
```

Work objects from the API expose this directly via `has_content` and `content_urls`:

```json
"has_content":  { "pdf": true, "grobid_xml": true },
"content_urls": { "pdf": "https://content.openalex.org/works/W1775749144.pdf",
                  "grobid_xml": "https://content.openalex.org/works/W1775749144.grobid-xml" }
```

Filter your candidate set with `has_content.pdf:true` (available in the [snapshot](/access/snapshot/) and the API; `content_urls` is API-only), then fetch each work by ID. This is convenient for small-to-medium sets, but at archive scale prefer the manifest above — the join is offline and costs nothing.

> **Warning:**
> Do **not** map work IDs to archive objects via `locations[].pdf_url`. That field is the *original publisher* URL, not the archive object — keying off it produces a lossy, inferred match. Use the manifest or the content endpoint instead.

## PDF quality and limitations

`has_content.pdf: true` means we hold a copy of the work's PDF. It doesn't promise you can extract text from it. Scanned PDFs have no text layer, and some publisher PDFs embed fonts with no Unicode map, so text tools return glyph codes instead of words. Those files are faithful copies of what the publisher serves.

We've checked every PDF we listed by 23 December 2026 for damage: bytes lost when we fetched the file, or a web page saved in place of the PDF. Most of the damaged files have been replaced with a whole copy or taken out of the manifest and the content API. About 2,000 that are probably damaged are still there, because the site they came from didn't answer when we asked for a new copy. New PDFs are checked as they arrive, and one that's cut short isn't stored. If you find a damaged file, please send the work ID to [support@openalex.org](mailto:support@openalex.org).

## TEI XML quality and limitations

GROBID ([project](https://github.com/kermitt2/grobid), [docs](https://grobid.readthedocs.io/)) is the state of the art for converting scholarly PDFs to structured TEI XML. But PDF parsing is genuinely hard, and a meaningful share of files will contain errors — missing or duplicated references, occasional self-references (the paper's own DOI picked up from its header or footer), wrong or partial header metadata, and the odd truncated section. You can see how GROBID performs field-by-field in [the project's own benchmarks](https://grobid.readthedocs.io/en/latest/benchmarks/Benchmarking/).

GROBID also can't parse every PDF. It doesn't do OCR, so scanned or image-only PDFs produce little or nothing useful, and unusual or malformed PDFs can fail outright. Filter on `has_content.grobid_xml:true` to limit your set to works where we have a parse.

The XML comes in two shapes, because the archive was built with more than one GROBID version. Most files are standard TEI: a `<TEI>` root with `<teiHeader>` and `<text><body>`. An older minority instead wraps a lowercase `<tei>` element inside `<html><body>`, with the section `<div>`s hanging directly off `<text>` and no `<body>` element inside the TEI. An extractor that hardcodes one shape will silently return nothing for the other, so match on local element names case-insensitively and fall back from `text/body/div` to `text/div`.

We pass GROBID's output through unchanged, including any errors it made. You can catch some with simple guard clauses — for example, **drop any reference whose DOI matches the work's own DOI**, and **cross-check GROBID's header metadata against the OpenAlex Work record** (which draws on Crossref and other sources independently of GROBID).

A lot of people today actually want Markdown rather than XML for LLM and RAG pipelines. We don't have Markdown parses yet, though they're on the roadmap. In the meantime you can roll your own by downloading the PDFs we provide and running them through one of the newer PDF→Markdown tools like [Marker](https://github.com/datalab-to/marker), [Docling](https://github.com/docling-project/docling), or [MinerU](https://github.com/opendatalab/MinerU).

## Licensing

The PDFs retain their original copyright. OpenAlex does not grant any additional rights to the content.

To check the license for a specific work, use the `best_oa_location.license` field in the API:

```
https://api.openalex.org/works?filter=has_content.pdf:true,best_oa_location.license:cc-by
```

This returns works that have downloadable PDFs and are licensed under [CC BY](https://creativecommons.org/licenses/by/4.0/).
