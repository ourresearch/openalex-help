---
title: "Author profile privacy"
updated: 2026-12-23
description: "What an author profile is, how to fix one, and how we handle requests to remove one — including privacy and personal-data requests."
tags: ["fixing"]
synonyms: ["remove my profile", "delete my profile", "personal data", "GDPR", "privacy", "consent", "right to be forgotten", "data removal", "email address", "why do you have my email"]
card: "Profiles are built from the public scholarly record. Errors are fixable; removal has a defined path."
---
OpenAlex indexes the world's scholarly research: [about 300 million works](https://openalex.org/works), gathered from public sources like publishers, repositories, Crossref, and ORCID. When several works share the same author, our system groups them into an **author profile**.

Your author profile isn't a biography, and nobody wrote it — it's generated automatically, and it contains only bibliographic facts that are already part of the public scholarly record: your name as printed on your papers, the affiliations listed on those papers, and public identifiers like your ORCID iD. If you've published research, you likely have a profile, just as you appear in a library catalog — no account or consent is involved, and there's nothing private in it.

Because profiles are assembled by an algorithm matching names across millions of works, they sometimes get things wrong: a paper by someone with a similar name lands on your profile, your work is split across two profiles, or an old affiliation shows up as current. **These errors are fixable, and we want to fix them.**

## Fixing your profile

Three ways, and you can use any of them:

1. **Claim your profile and fix it yourself.** Sign in at [openalex.org](https://openalex.org), find your profile, and [claim it](/how-to/fixing-authors/#how-do-i-claim-my-profile). Once verified, you can correct which works belong to you directly.
2. **Ask Claude.** With the free [OpenAlex connector](/how-to/ai-assistants/), say *"Make my OpenAlex author profile accurate"*: it claims the profile and makes the fixes with you ([how](/how-to/fixing-authors/#can-claude-fix-my-profile-for-me)).
3. **Send us a ticket.** If you can't claim the profile, [write to us](https://openalex.org/contact) with its OpenAlex ID and the works that are wrong or missing. We check each change against the record, and make the ones we can confirm.

A ticket is also the way to report an error in a work itself, such as a wrong date or open-access status: see [reporting data errors](/how-to/fixing-data-errors/).

Corrections are free and don't require any legal paperwork. Common fixes: removing works that aren't yours, merging duplicate profiles, splitting conflated authors, and correcting the ORCID on your profile. The full self-serve story is on the [fixing authors](/how-to/fixing-authors/) page.

One thing to know: fixes flow through our data pipeline, so they can take a few days to appear everywhere.

## Removing your profile

Some researchers ask us to delete their profile entirely. Here's how we handle that, honestly and up front:

- **We don't delete author profiles simply on request.** OpenAlex exists to provide a complete public record of scholarship, and that record includes who wrote what. A missing profile makes the record wrong for everyone who cites, funds, hires, or builds on your work. (This is the norm for scholarly databases generally — bibliographic indexes preserve the published record.)
- **Most removal requests are really correction requests.** If the reason you want your profile gone is that it's *wrong* — wrong papers, wrong affiliation, mixed up with someone else — a correction solves the actual problem, usually quickly. Start there.
- **A request to remove a whole profile goes to a person.** If you have specific circumstances — for example, a verified safety risk — email **privacy@openalex.org** and describe your situation. A person on our team reads it and replies. We weigh each request individually, acknowledge promptly, and aim to give you a substantive answer within 30 days. If we decline, we'll tell you why, and if you're in the EU or UK you can raise it with your data protection authority.
- **What we can and can't do.** We can remove an email address from our data ([below](#email-addresses-we-collect)), hide a name variant from a profile, remove an ORCID link from a profile, and delete an unclaimed profile once its works have been moved off it. We can't remove your name from the *works themselves*: bylines are the published record, supplied by publishers and repositories. To change a byline, contact the publisher of record; once they correct it, OpenAlex reflects the change.

## Email addresses we collect

Many researchers share a name. When the same email address is printed on two papers, the same person very likely wrote both, so an address helps us put your papers on your profile and not on a namesake's.

We collect email addresses that are publicly listed for researchers and clinical trial contacts, in sources such as papers, publishers' websites, university websites and clinical trial registries. We also use them to identify a paper's corresponding author, to match people named on trials to their author profiles, and to check or suggest a profile claim when you sign in with one of them.

We don't publish this collection, sell the addresses, or use them to send marketing email. (When a paper prints an address inside an affiliation line, the affiliation text we publish for that paper can include it.)

Email **privacy@openalex.org** to learn which of your addresses we hold and where we found them, or to have one removed. We then keep a scrambled code of it on a do-not-collect list, so that we don't collect it again.

## For institutions and repositories

If your institution received a data-subject request that requires removing a harvested record, and you've already removed it at the source, email privacy@openalex.org with the work ID and evidence of the upstream removal — we'll mirror it. We can't remove records that are still live at the source.

## The legal details

The formal version of this policy — what data we hold about researchers in the dataset, its public bibliographic sources, our legal basis for processing it, and how we handle correction and removal requests — lives in the "Personal Data in the OpenAlex Dataset" section of our [Privacy Policy](https://openalex.org/privacy).
