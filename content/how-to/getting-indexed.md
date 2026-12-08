---
title: "Getting indexed"
updated: 2026-12-08
description: "How to get your own work, your journal, your repository or your institution into OpenAlex."
tags: ["general"]
synonyms: ["journal indexing", "repository indexing", "add my journal", "add my repository", "add my paper", "missing paper", "work without a DOI", "add my report", "add my institution", "add my organization", "new institution", "institution not in OpenAlex", "ROR ID", "request a ROR record"]
card: "We don’t index journals directly — we harvest Crossref and friends, so get in there first."
---
OpenAlex indexes works — publications, datasets, theses, and so on — by harvesting the big scholarly [indexes](/data/indexes/): Crossref, DataCite, PubMed, and others, plus thousands of repositories. So "getting indexed" means getting your works into a place we already harvest.

## How do I get my own paper, report or book into OpenAlex?

Put it in a repository we harvest: [Zenodo](https://zenodo.org/), [Figshare](https://figshare.com/), your university's repository, or [arXiv](https://arxiv.org/) for a preprint. Zenodo and Figshare give it a DOI for free, and it reaches OpenAlex on its own, usually within a few days. If it doesn't land on your author profile by itself, [add it there](/how-to/fixing-authors/#how-do-i-add-or-remove-works).

We don't add works by hand on request. Every work in OpenAlex comes from a source we harvest, so anyone can trace a record back to where it came from. A work that lives only as a PDF on a project or conference website has no such source, so a repository deposit is the way in. It also gives the work a lasting home and a DOI that other services pick up too.

## How do I get my journal indexed in OpenAlex?

Get your articles into one of the [indexes](/data/indexes/) we harvest, and they'll flow into OpenAlex automatically. For most journals that means registering DOIs through [Crossref](https://www.crossref.org/) (or [DataCite](https://datacite.org/), for data-heavy publishing). Beyond OpenAlex, DOIs are infrastructure your articles should have anyway — they're how citations, reference lists, and discovery services link to your work across the whole scholarly ecosystem.

Once your DOIs are registered, no separate OpenAlex submission is needed: new records show up as we harvest.

## How do I get my repository indexed in OpenAlex?

Check whether we already harvest you at [openalex.org/sources?filter=type:repository](https://openalex.org/sources?filter=type:repository); if not, email [support@openalex.org](mailto:support@openalex.org?subject=Add%20my%20repository) with your OAI-PMH endpoint URL and we'll add it. That's the whole process: no form, no validator. The full recipe, the endpoint checklist, and how to read your source's Harvest tab afterwards are on [Repositories](/how-to/repositories/#how-do-i-get-my-repository-harvested-by-openalex).

**Running a journal on OJS?** OJS exposes an OAI-PMH endpoint, so journals often ask to be registered as repositories. Which path fits depends on DOIs. If your articles have Crossref DOIs, nothing more is needed: they arrive through Crossref, with the journal as their source. If they don't, we can harvest your OJS endpoint like a repository, but matching and metadata are weaker that way, and the lasting fix is still to register DOIs. Running a platform for several journals? [Metadata for publishing platforms](/how-to/platform-metadata/) covers what we read from Crossref, your pages and your feed, and how to get each journal's feed counted as the publisher's copy.

## How do I get my institution into OpenAlex?

Get it into [ROR](https://ror.org/), the Research Organization Registry. Every OpenAlex [institution](/data/institutions/#grounded-in-ror) is a ROR record: we load ROR every day and create an institution for each new record it publishes. We don't create institutions any other way, so there's nothing to send us, and an institution needs no plan, membership or fee.

1. **Check ROR first.** Search [ror.org/search](https://ror.org/search) for your organization, under its other names too. If it has a record, it's already in OpenAlex: look it up by its ROR ID, as in [`api.openalex.org/institutions/ror:042nb2s44`](https://api.openalex.org/institutions/ror:042nb2s44) for MIT.
2. **If it doesn't, request one from ROR.** Anyone can, for free, from [ROR's registry page](https://ror.org/registry/). ROR decides what to add. It looks for published research (articles, datasets) that names your organization as an author affiliation, by more than one person and not only self-published, so a brand-new organization usually needs some published work first. Approved requests take a few weeks to appear in ROR.
3. **We pick it up.** A few days after ROR publishes the record, the institution appears in OpenAlex. You don't need to tell us.
4. **Your works link up on their own.** We link a work to an institution by matching the affiliation its authors print on it (see [raw affiliation strings](/data/raw-affiliation-strings/)). When we add an institution, we re-match the affiliations already in OpenAlex that could name it, so earlier papers are linked too, and new papers are matched as they arrive. Print the same name ROR uses, with the city and country, on every paper.

Your papers don't wait for any of this. Each one comes into OpenAlex through its publisher or repository ([see above](#how-do-i-get-my-own-paper-report-or-book-into-openalex)), with its authors and the affiliation they printed, whether or not the organization is in ROR yet. Until it is, the paper's country still comes from the address in that affiliation ([country assignment](/data/institutions/#country-assignment)).

Already in ROR, but works are missing or matched to the wrong place? That's [Fixing affiliations](/how-to/fixing-affiliations/). A wrong name, parent or location is fixed at ROR, and the fix flows to OpenAlex the same way ([how](/how-to/fixing-affiliations/#how-do-i-fix-my-institutions-name-hierarchy-or-other-metadata)).

## My journal or repository is indexed, but works are missing. What now?

For repositories, this is common and usually isn't a harvesting failure — see [Repositories](/how-to/repositories/) for how to troubleshoot coverage. For journals, check that the missing articles have registered DOIs; if they do and they're still absent after a few weeks, [file a support request](https://openalex.org/contact) with a few example DOIs.
