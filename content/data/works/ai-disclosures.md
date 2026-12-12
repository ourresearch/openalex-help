---
title: "AI disclosures"
updated: 2026-12-12
description: "Which works say AI was used to make them: has_ai_disclosure (true or false, a filter) and ai_disclosure (the work's own statement, word for word). What counts, why false never means no AI was used, how we find the statements, and how often we're right."
tags: ["reference"]
synonyms: ["AI use", "AI statement", "AI declaration", "generative AI", "ChatGPT", "LLM", "AI-assisted", "AI-generated", "AI authorship", "has_ai_disclosure", "ai_disclosure", "declaration of generative AI"]
---
More and more papers say AI helped make them. But the statement turns up in a different place and in different words each time, so it was hard to count those papers or leave them out. Now you can do both. [See every work with an AI disclosure on the website](https://openalex.org/works?page=1&filter=has_ai_disclosure:true)<span data-live-count="has_ai_disclosure:true" data-live-text=" ({n} right now)" hidden></span>.

Every work has two fields. [`has_ai_disclosure`](/data/works/attributes/#has_ai_disclosure) is `true` if the work itself says AI helped make it. [`ai_disclosure`](/data/works/attributes/#ai_disclosure) gives you that statement, word for word.

> **The one thing to know:** `false` means we found no statement. It never means no AI was used.

## What counts

Any use counts, from fixing grammar to doing the whole paper. That includes writing, coding, analyzing data, making figures and finding literature.

- [A cancer study](https://openalex.org/W4402787075) in the International Journal of Epidemiology: "The authors employed Grammarly and ChatGPT to correct the grammar in the paper."
- [A mathematics preprint](https://openalex.org/W7249847965) on arXiv: "GPT 6.2-Astra was used to obtain the first proof of Theorem 1.1. All text in this note was written by the authors, with the help of GPT 6.2-Astra for proofreading."

A writing tool such as Grammarly counts when the paper calls it AI or lists it under its AI statement. "No AI was used, except for language editing" counts too.

A statement that no AI was used doesn't count. Neither does a paper that is only about AI, or that studies an AI model, or a notice the publisher adds to every paper about its own use of AI.

A disclosure is no judgment of the work. Many journals ask for one, and a paper that has one is doing what it was asked.

Nor does it change the byline. An AI is listed as an author only when the work lists it as one, with the [author type](/data/author-types/) `software-agent`.

## What false means

Plenty of authors use AI and don't say so, and we can only find a statement in text we hold.

We look at works published from 2023 on. We read the full text where we have it. Otherwise we read the abstract, where disclosures are rare. So an older work, or one we have no text for, is `false` whatever its authors did.

To compare years, fields or journals, count only works whose text we hold: `has_fulltext:true,publication_year:2023-`. Even then, the share that discloses AI use is a floor for the share that used it.

## Use it

Filter or `group_by` on `has_ai_disclosure`:

```bash
# Works on CRISPR that say AI was used
curl "https://api.openalex.org/works?search=crispr&filter=has_ai_disclosure:true"

# The share that says so, by year: divide the first by the second
curl "https://api.openalex.org/works?filter=has_ai_disclosure:true,has_fulltext:true,publication_year:2023-&group_by=publication_year"
curl "https://api.openalex.org/works?filter=has_fulltext:true,publication_year:2023-&group_by=publication_year"
```

[OQL](/access/oql/) gets that share in one go: `get the percent with an AI disclosure of works where it has full text by year since 2023`. For a list, write `get works about crispr where it has an AI disclosure`.

## How we find them

Patterns find the passages that mention AI use. An AI model reads each one, and a stronger model checks the less certain ones.

No model writes the statement. The model points to the passage, and our code copies it from the work's own text. We keep the first 100 words, then "…".

Every night we check new works and works whose text changed.

## Known gaps

Of 100 works we mark `true`, about {PRECISION} do disclose AI use. We find about {RECALL} of every 100 disclosures in the full text we hold. (Two other AI models checked {N} works in December 2026.)

Text copied from a PDF can carry over a broken word or a stray page header. When a statement is too garbled to quote, `has_ai_disclosure` is `true` and `ai_disclosure` is null.

Did we get one wrong? [Report it](/access/fixing-errors/works/#wrong-ai-disclosure) with the work's ID and the sentence in the paper.
