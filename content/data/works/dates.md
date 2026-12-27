---
title: "Dates"
updated: 2026-12-26
description: "How OpenAlex dates a work: by when it was first published, not when its DOI was registered or its content was collected. Which record's date wins, the corrections we make, the dates we refuse, and what to do when a date looks wrong."
tags: ["reference"]
synonyms: ["wrong date", "wrong year", "publication year", "publication date", "online first", "print date", "issue date", "DOI registration date", "January 1", "1 January", "dataset year", "preprint date", "date precision", "conference date", "conference year", "IEEE proceedings"]
---
You look up your paper and OpenAlex says 2023, while your CV, the journal's citation and Scopus say 2024. Date questions are among the most common reports we get, because one wrong year breaks year filters, trend charts, CVs and funder reports.

**A work's date is when it was first published: when it was made public.** Not when its DOI was registered, which is bookkeeping and often years later. Not when its content was made or collected: the day an experiment ran or a sample was taken. Watson and Crick's DNA paper is 1953 because *Nature* published it then, not 1952, when the X-ray photo was taken.

Records often don't say when a work was published, or say it wrongly. The sections below show which record OpenAlex believes, the best evidence it uses when a record is silent, and where it still falls short.

## Which record's date the work takes

A work gathers several records of itself: its publisher's DOI record, a PubMed record, repository copies and more. Its date comes from its most trusted record that states one, in this order:

1. Crossref (the published version's record ahead of a preprint's)
2. DataCite
3. PubMed
4. Microsoft Academic Graph (MAG)
5. Repositories
6. The work's landing page, then its PDF
7. The smaller DOI registration agencies: mEDRA, then the EU Publications Office, then KISTI, then Airiti

Among records of the same rank, the earliest date wins. The corrections below then apply. A copy posted more than two years after other records show the work existed, such as a preprint server's copy of an old paper, ranks after every other record.

## Online first, then print

The online date wins, so an article published online in one year and printed in the next year's issue shows the earlier year. For a Crossref record (most journal articles), the date is the earliest publication date the publisher states: issued, published, published online, published in print, posted or approved. *Oil sands and the marine environment* ([W2567372134](https://api.openalex.org/works/W2567372134?select=id,doi,publication_date,publication_date_precision)) went online on 20 December 2016 and appeared in the March 2017 issue: `2016-12-20`. Indexes that count the print issue's year put such articles a year later, so OpenAlex's counts by year can run a little earlier than theirs.

## The DOI registration day

OpenAlex uses the day a DOI was registered in one case only: as evidence of when the work went online, when the publisher's Crossref record states no online and no posted date (a conference paper whose record states no date at all takes its conference's date first, below). Some publishers deposit only a print date, and a new article's DOI usually goes live the day the article does.

- Registration not used: `10.1162/rest_a_01152` ([W4200421353](https://api.openalex.org/works/W4200421353?select=id,doi,publication_date,publication_date_precision)) was registered in December 2021. Its record states an online date of 19 March 2024, so it shows `2024-03-19`.
- Registration as the stand-in: `10.3934/dcdss.2019018` ([W2885960646](https://api.openalex.org/works/W2885960646?select=id,doi,publication_date,publication_date_precision)) states only the print year 2019 and no online date. Its DOI was registered on 12 August 2018, so it shows `2018-08-12`.
- Conference papers take their conference's date: a conference paper whose Crossref record states no date at all takes its conference's date from the same record before the registration day: the conference's start date, else the year in an IEEE DOI, else the year in the proceedings title or the conference's name (a title or name that names more than one year gives none), when that year is earlier than the year the DOI was registered. IEEE registered the DOIs of many older proceedings in 2002-2006 with no dates: `10.1109/icip.1996.559498` ([W1526090544](https://api.openalex.org/works/W1526090544?select=id,doi,publication_date,publication_date_precision)), a paper of the 1996 International Conference on Image Processing, was registered on 23 December 2002 and shows 1996 (`1996-01-01`, precision `year`).

The API doesn't mark when a date is the registration day: `2018-08-12` above has [`publication_date_precision`](/data/works/attributes/#publication_date_precision) `day`, as a date the publisher states would, and no field or filter picks these works out. The dates the publisher states are in its Crossref record.

## Old articles put online later

Several publishers deposited their back catalogues in Crossref with one date: the day the scanned article went online. When the work's own PubMed record, naming the same DOI, dates it two or more years earlier, the PubMed date wins. A 1986 *Nephron* article, `10.1159/000183994` ([W2078174239](https://api.openalex.org/works/W2078174239?select=id,doi,publication_date,publication_date_precision)), has only `2008-12-05` in Crossref and shows 1986. An old article with no PubMed record keeps the date its Crossref record states.

## Preprints and their published articles

A preprint and its published article are one work, and the work takes the published article's date. This is the one place a work's date is not its earliest public version: the article is the work, and the preprint is an earlier version of it, kept as another [location](/data/locations/) (see [DOIs](/data/works/dois/)). So a preprint's year can move when OpenAlex matches it to its article. *The NumPy Array* ([W2146292423](https://api.openalex.org/works/W2146292423?select=id,doi,publication_date,publication_date_precision)) was posted to arXiv in February 2011 and published in *Computing in Science & Engineering* in March 2011: March 2011.

## Datasets and other DataCite records

A DataCite record must state a `publicationYear`, and it can list dates of many kinds. Issued (DataCite's word for published or distributed), Available and Copyrighted say when the work was made public; most others say something else, such as when a sample was collected, when the record was last edited or when the DOI was deposited. OpenAlex starts from the record's Submitted date, else its earliest date, and corrects it where it disagrees with `publicationYear` or the record's release dates:

- A record with no dates listed, whose DOI was registered in a later year than its `publicationYear`, takes its `publicationYear`. *Data for EMSL Project 51773 from April 2021* ([W7216203787](https://api.openalex.org/works/W7216203787?select=id,doi,publication_date,publication_date_precision)) was registered in October 2026 with `publicationYear` 2021, and shows 2021 (`2021-01-01`, precision `year`).
- A date in a later year than `publicationYear` gives way to an Issued date in or before that year, else an Available or Copyrighted date in that year, else 1 January of `publicationYear`.
- **An earlier Issued date wins.** When the record states an Issued date earlier than the date it would otherwise take, and that date isn't itself a release date (often it is the day the DOI was deposited), the work takes the Issued date, or an Available date if one is earlier still. DANS (`10.17026`) is left out: its Issued dates aren't release dates. A fusion-experiment dataset from Japan's National Institute for Fusion Science ([W6898373851](https://api.openalex.org/works/W6898373851?select=id,doi,publication_date,publication_date_precision)) was issued on 3 April 2023 and deposited for its DOI in October 2024, with `publicationYear` 2024; it shows `2023-04-03`.
- **Dates about the content give way.** Collected, Coverage and Valid dates say what the data covers. When one would put the work before its `publicationYear`, or earlier in that year than the record's release, the work takes the record's earliest Issued, Available or Copyrighted date in `publicationYear` instead, when the record states one.
- **Records that aren't papers** (datasets, samples, images, software and the like) never take a Collected, Coverage, Valid, Updated, Accepted or Other date from before their `publicationYear`: they take their earliest release date in or before that year, else 1 January of `publicationYear`. A Geoscience Australia sample ([W6976269109](https://api.openalex.org/works/W6976269109?select=id,doi,publication_date,publication_date_precision)) collected in 2000, with `publicationYear` 2021 and no release date, shows 2021 (`2021-01-01`, precision `year`).
- A Submitted, Accepted or Created date in the year before `publicationYear` gives way to a release date in `publicationYear`, when the record states one.
- **Protein Data Bank structures** (DOIs starting `10.2210/pdb`) take their release date, the record's Available date, never the day they were deposited: a structure is public only once it is released, often months later. Their Crossref copies take the same date. Structure 21DO ([W7115164062](https://api.openalex.org/works/W7115164062?select=id,doi,publication_date,publication_date_precision)) was deposited on 9 December 2025 and released on 18 November 2026; it shows `2026-11-18`.
- Records from Thailand's DOI agency, the National Research Council of Thailand (NRCT), often state years in the Thai Buddhist era, which runs 543 years ahead of the common era. OpenAlex reads their years from 2400 to 2700 in that calendar, so 2559 is 2016. A Thammasat University thesis ([W6942348539](https://api.openalex.org/works/W6942348539?select=id,doi,publication_date,publication_date_precision)) whose record says `publicationYear` 2559 shows 2016 (`2016-01-01`, precision `year`).

Otherwise a Submitted date stands, because a dataset moved from an older repository often states its first release there as Submitted.

## Microsoft Academic Graph

MAG is a frozen copy of Microsoft's index, last updated in 2021. When every repository record of a work states one year at least six years earlier than MAG's, and no Crossref, DataCite or PubMed record dates the work, the repository year wins. *Doe v. Commonwealth's Attorney* ([W3162698795](https://api.openalex.org/works/W3162698795?select=id,doi,publication_date,publication_date_precision)), in volume 53 of the *Denver Law Journal*, carries MAG's 2021, the day it was put online; its repository says 1976, and it shows 1976.

## Dates we refuse

OpenAlex never takes these dates from a record:

- **Placeholders for "no date":** `1970-01-01` and `1969-12-31` (the Unix epoch, from journal systems with no date set), `1899-12-30` (a spreadsheet's day zero), and `1000-01-01`, `1400-01-01`, `1500-01-01`, `1800-01-01` or `1900-01-01` on a journal that didn't exist yet. The work takes another record's date, or the year its own landing page states, or no date at all. A *Journal of Networks* paper ([W2007178635](https://api.openalex.org/works/W2007178635?select=id,doi,publication_date,publication_date_precision)) whose record said `1969-12-31` shows 2014.
- **CiteSeerX dates:** CiteSeerX is a frozen web crawl, and its dates record when the crawler found a paper, so its copies never date a work.
- **Dates more than 12 months ahead:** these are errors (embargo ends, planned dates, typos like 2050), and the work takes the day it was added to OpenAlex, its [`created_date`](/data/works/attributes/#created_date), instead. A Zenodo dataset ([W7222791943](https://api.openalex.org/works/W7222791943?select=id,doi,publication_date,publication_date_precision)) whose record said `2035-10-12` shows `2026-10-18`. Dates within the next 12 months stay (forthcoming issues, embargoes), so no work is dated later than next year.
- **Years 2400 and later:** never read as a date (Thai Buddhist-era years, [above](#datasets-and-other-datacite-records), are converted first); the work takes another record's date, or none.

A work left with no date has `null` [`publication_date`](/data/works/attributes/#publication_date) and [`publication_year`](/data/works/attributes/#publication_year) ([`publication_year:null`](https://api.openalex.org/works?filter=publication_year:null) finds them).

## Filling in what records don't say

A work's `publication_date` is always a full date. When its record gives only a year, OpenAlex shows 1 January; when it gives a year and a month, the 1st. The Crossref record of a 2020 *Lancet* study of COVID-19 patients in Wuhan ([W3009885589](https://api.openalex.org/works/W3009885589?select=id,doi,publication_date,publication_date_precision)) says only March 2020, so it shows `2020-03-01`, precision `month`. [`publication_date_precision`](/data/works/attributes/#publication_date_precision) (`day`, `month` or `year`, or `null` when we can't tell) says how much of the date the record states. It describes detail, not certainty: a `day` date can be a stand-in such as a registration day. About a third of works are dated 1 January, most because their record gives only the year.

When one record gives only a year and another record of the same work (its PubMed record, or another of its DOIs) states the month or day within that year, the finer date wins. The year never changes.

The same holds within one Crossref record. Many publishers give the issue's month and, separately, the day the article went online. When both fall in the same month, the day wins: `10.1162/rest_a_01152`, [above](#the-doi-registration-day), states March 2024 for the issue and 19 March 2024 online, and shows `2024-03-19`, precision `day`. The month never changes.

Some publishers deposit a book's year-only date as 31 December (De Gruyter, and the university presses whose books it hosts). A 31 December in a Crossref book or chapter record counts as giving only the year: the work shows 1 January, precision `year`, unless the record states a finer date in that year.

Where no record states a date in a form we can parse (about 7 million works, mostly in the expansion corpus), the year comes from a one-time fill, taken from the text of the work's own records or from its article page. Most of it was read by a language model and kept only where the model was confident; an audit found about 1.5% off by more than a year.

## Other dates on a work

These record OpenAlex's own history, not publication: [`created_date`](/data/works/attributes/#created_date) is the day the work was added to OpenAlex (many older works show `2016-06-24`, the day MAG was loaded; it also stands in for a date more than 12 months ahead, above), [`updated_date`](/data/works/attributes/#updated_date) is the last change to the work, and a [location's](/data/locations/) `ingested_at` is when OpenAlex fetched that copy.

## When the date is wrong

First check whether the rule is at work: an online-first year earlier than the print citation, a preprint taking its published article's date, or 1 January from a record that gives only the year.

If the date is wrong in the work's Crossref or DataCite record, ask the publisher or registrant to correct it there; OpenAlex follows on its next update. If OpenAlex took the wrong record's date or read it wrongly, [report it](/how-to/fixing-data-errors/). Our [curators](/data/curations/) can set a date by hand only on works with no Crossref or DataCite record, from what the work's own pages state.

## In the API

Filter with `from_publication_date`, `to_publication_date`, `publication_year` and `publication_date_precision`. Works from January 2024 dated at least to the month, leaving out year-only dates: [`/works?filter=publication_date_precision:day|month,from_publication_date:2024-01-01,to_publication_date:2024-01-31`](https://api.openalex.org/works?filter=publication_date_precision:day|month,from_publication_date:2024-01-01,to_publication_date:2024-01-31). Each field is described on [Attributes](/data/works/attributes/#publication_date).
