---
title: "Citations"
updated: 2026-12-12
description: "How OpenAlex builds citations and references — reference extraction and matching, why counts can differ from the PDF, and the Field-Weighted Citation Impact (FWCI) metric."
tags: ["reference"]
---
Every work in OpenAlex knows which works it cites and which works cite it. This page covers how those links are built, and the citation metric derived from them.

> [!claude]
> You can ask Claude: *"Who cites W2741809807, what does it reference, and what's its FWCI?"* It lists the citing and referenced works and can summarize the follow-up work. (Claude can't total citations across a set of works yet: use the website, or the API's `cited_by_count_sum=true`.) Set up once: [Using OpenAlex with an AI assistant](/how-to/ai-assistants/).

## Citations and references

Every work carries a list of the works it cites ([`referenced_works`](/data/works/attributes/#referenced_works)) and a count of the works that cite it ([`cited_by_count`](/data/works/attributes/#cited_by_count)). Both are built from the same process: extracting each work's reference list, then matching those references to other works already in OpenAlex.

When OpenAlex creates a work record, it pulls the reference list from the record's source (Crossref, PubMed, and similar). When the work is open access, OpenAlex can also extract references directly from the PDF, which fills gaps for works whose source records omit references. Each extracted reference is then matched to an existing work. A reference that prints a DOI, PubMed ID or arXiv ID is matched by that ID. A reference with no ID is matched by its text: since November 2026 a reference matcher finds the works whose metadata is closest in meaning to the printed reference, then a model reads the reference next to each candidate and links it only when it is confident, so a reference it can't place is left unlinked rather than guessed. For papers with an arXiv version, a second pass then reads the references the matcher left unlinked and links one by its title when the reference prints the work's full title, starts with its first author's surname and gives a year within one of the work's. This catches, for example, a conference paper cited by its venue ("In International Conference on Learning Representations") whose only OpenAlex record is its arXiv preprint. On random samples, 99% of its links were right; it runs every day since 25 November 2026, and its links appear the night after. New reference lists are matched every night as they arrive, so a newly added paper's references are linked the night its list is read. On a random sample of about 500 of these text matches, about 97% were judged right. A successful match counts as a **reference** in the citing work and a **citation** of the cited work. Each work's full list, line by line with the work each line links to, is at [`/works/{id}/references`](/data/works/references/).

On a sample of about 110,000 printed references from about 3,500 papers across OpenAlex (November 2026; AI judges checked every reference, and we checked a sample by hand), OpenAlex links about 82% of the references whose cited work is in OpenAlex, and about 96% of the citations it serves are estimated as right (25 November 2026). Older links inherited from Microsoft Academic Graph (MAG) now count only for works whose own reference list we don't hold: where we hold a work's list, its citations come from that list.

Because citations are built by matching, a work's `referenced_works` can be *shorter* than the reference list printed in its PDF. The common reasons: the cited work isn't in OpenAlex (references to unknown works are dropped); the source record's references differ from the final PDF; many Crossref records include no references at all; or a reference has no ID and the matcher wasn't confident enough to link it.

## Field-Weighted Citation Impact

[`fwci`](/data/works/attributes/#fwci) is a [snowball metric](https://arma.ac.uk/wp-content/uploads/2021/08/Snowball-Metrics-Recipe-Book-edition-2.pdf) normalizing a work's citations for its type, publication year, and [subfield](/data/subfields/). The formula is `citations received / citations expected`: **1.0** is world average, **2.0** is twice expected, **0.5** is half.

- **Citations received** (numerator): citations in the publication year plus the three following years.
- **Citations expected** (denominator): the average of that same 4-year received count over every work with the same year, type, and subfield (articles split journals vs. conference proceedings). Recomputed every night; [calculation code](https://github.com/ourresearch/openalex-walden/blob/main/notebooks/end2end/CreateWorksEnriched.ipynb).

FWCI follows the standard [recipe book](https://arma.ac.uk/wp-content/uploads/2021/08/Snowball-Metrics-Recipe-Book-edition-2.pdf), so the math matches other databases, but the *inputs* differ: OpenAlex is more comprehensive (many uncited works pull the expected value down, raising FWCI for cited works); we classify each work into a single subfield from its own text, not its journal; and our publication year is typically the first-online date. Only five [types](/data/work-types/) get an FWCI: `article`, `review`, `book`, `book-chapter` and `conference-paper`, and only when the work has a publication year and a [topic](/data/topics/) (which gives its subfield). Every other work, preprints, letters, editorials, dissertations and datasets included, reads `null`. About [223 million](https://api.openalex.org/works?filter=fwci:!null) of the 300 million works in the default view (74%) carry one (December 2026).
