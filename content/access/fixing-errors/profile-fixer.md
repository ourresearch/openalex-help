---
title: "The Profile Fixer"
updated: 2026-12-28
description: "The Profile Fixer corrects OpenAlex author profiles across a whole institution: what it fixes, how we checked it, how long it takes, and how to ask for it."
tags: ["reference"]
synonyms: ["profile doctor", "fix all author profiles", "institution author profiles", "author disambiguation service", "clean up author profiles", "duplicate author profiles"]
---
The Profile Fixer corrects author profiles across a whole institution in [OpenAlex](https://openalex.org), the free, open index of 300 million scholarly works. It's a paid service that we run for you. This page is for anyone deciding whether to have it run at their institution.

## What goes wrong, and why it matters

An author profile gathers one researcher's papers. OpenAlex builds profiles automatically, and they go wrong in two ways: one person's papers end up split over several profiles, or a namesake's papers get mixed in.

Those mistakes carry into whatever is built on the profiles: a researcher's citation count, a department's report, a list of experts.

## What it does

For each researcher, the Profile Fixer works out who they are from their name, institutions, co-authors, field and, when there is one, ORCID iD. Then AI models decide, paper by paper, what is theirs.

Take a John Smith who studies seaweed in Oklahoma. His papers on a duplicate profile, or on no profile at all, move to his main one. Papers by other John Smiths come off.

## Who it covers

It covers everyone with at least three papers in OpenAlex that name your institution, past and present. That can miss recent hires, library staff, and some people in the humanities and social sciences. If you need them included, tell us when you write.

It leaves alone any profile its researcher has [claimed](/how-to/fixing-authors/): they stay in charge of it.

## How we know it works

In autumn 2026 we ran it at 33 member institutions and changed about 700,000 profiles. At four of them, in France and Germany, we picked 1,050 of the covered researchers at random. Two AI models from different companies, working separately from the Profile Fixer, judged which of the papers in OpenAlex under each person's name were really theirs. A third settled their disagreements. We scored the results with a [published measure](https://doi.org/10.1162/qss_a_00019):

| Average per researcher | Before | After |
|---|---|---|
| Their papers in OpenAlex that are on their profile | 76% | 97% |
| Papers on their profile that are really theirs | 96% | 99% |

All four improved on both. A test on 300 researchers at a university in the United States gave similar results, though we didn't apply those changes.

It isn't perfect. Very common names are the hardest, and some profiles that mix several people stay mixed.

## How long it takes, and what you do

A run usually goes from start to live in a few days. You have no lists to check and no CVs to send. The changes appear on openalex.org and in the API, and other tools pick them up when they next refresh their OpenAlex data.

## What happens afterward

The corrections stay: each one is recorded as a [curation](/data/curations/), which our nightly updates keep. New papers are matched to profiles automatically, so a mistake can still creep in later.

If something looks wrong, the researcher can [claim their profile and change it](/how-to/fixing-authors/), a curator at a member institution can [change it for them](/access/fixing-errors/authors/#fixing-a-profile-that-isnt-yours), or you can [tell us](https://openalex.org/contact). For a handful of profiles, those routes are all you need, and they cost nothing extra.

## How to ask for it

We offer the Profile Fixer at cost: your institution covers what its run costs us, which depends mostly on how many researchers have published there. Email [sales@openalex.org](mailto:sales@openalex.org) with your institution's name. We'll tell you whether it has already had a run, and what one would cost.
