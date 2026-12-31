---
title: "Usage grants"
updated: 2026-12-31
description: "Free OpenAlex API usage, starting at $100, for people building AI or other software that reviews, checks or audits research papers at scale."
tags: ["reference"]
synonyms: ["grant", "grants", "free credits", "research credits", "academic discount", "waiver", "sponsorship", "AI review", "literature audit"]
card: "Free API usage, starting at $100, for projects that check research papers at scale."
---
Checking research papers with AI has become cheap, but you still need the papers: the list, the text and the citations. And when the checking is done, the results usually sit on a project's own website, where someone looking up the paper never sees them.

OpenAlex usage grants help with both. **If you're building software that reviews, checks or audits research papers at scale, you can apply for free API usage, starting at $100.** In return, we ask you to publish your reviews, with a person's name on them, so we can link them to the papers.

## Do you need one?

Every OpenAlex account already gets $1 of free API usage a day, which covers 100 full-text downloads or the abstracts of a million works. If that's enough, [create an account](https://openalex.org/signup) and start with our tutorial, [Audit the Literature with AI](/tutorials/audit-the-literature/). If it isn't, apply.

## Who can apply

Anyone can apply, anywhere in the world: students, independent researchers, labs, nonprofits and companies. You don't need a university affiliation. We choose by the project: which papers you'll check, what you'll check them for, and how you'll share the results. It's one grant per project, but you can ask for another when you've used it.

## What you get

A grant adds $100 of API usage to your OpenAlex account. It lasts 12 months, and it's used only on days when you've spent your free $1. At our [usual prices](/access/example-costs/), $100 buys any one of these:

| What | How much $100 buys |
|------|--------------------|
| [Full-text downloads](/access/fulltext/) (PDF or XML) | 10,000 |
| [Searches](/api/searching/) | 100,000 |
| Lists of works with their abstracts, citations and authors | 1 million lists of 100 works each |

OpenAlex has about 300 million works. About 155 million have an abstract, and 70 million have full text you can download.

**If your project needs more than $100,** tell us how much and why. We may be able to grant more, and we decide case by case. A grant can't be used to pay for AI models.

## What we ask

In return for a grant, we need two things from you:

1. **Publish your reviews openly,** and say which paper each one is about. Publish what you found, not the text of the papers.
2. **Put a person's name on them.** Somebody has to answer for the findings, as an author. An organization or a username alone isn't enough.

We'd also like you to publish them in a way that lets us link them to the papers in OpenAlex, where other people and their AI agents will find them:

- **Give each review a DOI.** We can't link an AI review without one.
- **Write one review per paper, each with its own DOI.** We strongly prefer this to one big record about many papers. Readers get straight to what you found about their paper, and you can correct or withdraw one review without touching the rest. If you have hundreds or thousands, [Zenodo's API](https://developers.zenodo.org/) can create the records for you.
- **Keep them somewhere that will last,** such as Zenodo or your university's repository, not only on your project's website.
- **Say what each one reviews.** Set the type to **Peer review**, and add the paper's DOI under the relation **Reviews** ([how to do it](/data/link-types/#reviews)).
- **If an AI did the checking,** say so in the description, and say which model. We [mark those reviews](/data/link-types/#ai-reviews) so readers know.

**If one record per paper won't work for you,** publish one record for the whole collection, with its own DOI. Put the person who answers for the findings as its author and the DOI of every paper you checked under **Reviews**, and add a file with your finding for each one. Then tell us the DOI. We can't promise to link every collection, but [one such record](https://doi.org/10.5281/zenodo.25527982) already shows on 169 papers.

Before you say a paper is wrong, check the finding yourself and [give its authors a chance to respond](/tutorials/audit-the-literature/#before-you-publish-a-finding).

### An example

The journal *Replication Research* had an AI rerun the code and data behind one preprint, with a person supervising. It published [the result](https://doi.org/10.5281/zenodo.24529000) on Zenodo as a review of that preprint, with its own DOI, a person as its author, and the AI model named in the description. OpenAlex now lists it on [the preprint's page](https://openalex.org/W4414247943), marked "AI review, read with caution".

## How to apply

Email [support@openalex.org](mailto:support@openalex.org?subject=Usage%20grant) with the subject **Usage grant**. A few sentences will do:

- what you're building, with a link if there is one
- which papers you need, and roughly how many
- how you'll publish the reviews, and who will sign them
- the email address on your [OpenAlex account](https://openalex.org/signup)

We aim to answer within a week.

## Why we do this

We think that by the end of 2027, the same paper will be checked many times, by many people's AI agents, each looking for something different. That could make the research literature much better, if the checks are open and linked to the papers they're about. We want OpenAlex to be the open place that links them.
