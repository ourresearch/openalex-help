---
title: "Works"
updated: 2026-12-12
description: "How to report errors on works — wrong open-access status, broken fulltext links, bad metadata — and what makes a report we can act on."
tags: ["reference"]
---
Errors on [works](/data/works/) — wrong open-access status, broken links, bad metadata, duplicates, missing works — are fixed by ticket: [file one at openalex.org/contact](https://openalex.org/contact). Our AI agents turn reports into structured corrections, verify them, and apply them (see the [overview](/access/fixing-errors/) for how that pipeline works).

What makes a report fixable:

- **The work's ID or DOI** (e.g. `W2741809807` or `10.7717/peerj.4375`) — not just a title.
- **What's wrong** — the specific field or claim.
- **What's right** — the correct value.
- **Evidence** — a URL we can check.

## Wrong open-access status

This is the single most common report we get, and the most common kind is OpenAlex calling a paywalled article open. For that one, include the work's ID and the link where you hit the paywall.

Reporting the other way round, that a work we call closed is free to read? Check first where you're reading it from: on a university network or VPN, a paywalled article can *look* free because your library already pays for it. So **check the article from outside your university network and VPN.** Your phone on cellular data works well.

If the work really is open, **include the URL of the free-to-read copy** — that URL is the fix. Without it, there's nothing we can act on. For what counts as open, see [Open access](/data/works/open-access/).

## Broken or wrong fulltext link

A related case: OpenAlex says a work is open but the link is broken — it 404s, points at the wrong article, or lands on the wrong file. Report it like any other work error, and include the broken URL plus, if you know it, the URL it should be.

## Wrong retracted or pulled flag

If a work is marked [pulled](/data/works/pulled/) (retracted, withdrawn or removed) and isn't, or was pulled and we don't say so, report it with the work's ID or DOI and a link to the publisher's or host's notice. Our curators correct `is_pulled` (and `is_retracted`) with a [curation](/data/curations/), which wins over every source and takes effect the next night.

## Wrong AI disclosure

If we missed an [AI disclosure](/data/works/ai-disclosures/), marked a work that has none, or copied the wrong passage, report it with the work's ID and the sentence in the paper.

## Why work errors happen

A work's record is assembled from upstream sources (Crossref, repositories, PubMed, and others), then matched, deduplicated, and enriched — and every step can introduce errors: the upstream metadata can be wrong, a fix upstream may not have reached us yet, or our own matching and extraction can slip. See [How it's built](/data/how-its-built/) for the pipeline. None of that changes what to do — file a ticket either way — but it can explain what you're seeing.
