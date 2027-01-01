---
title: "Fixing authors"
updated: 2027-01-01
description: "Claim your OpenAlex author profile and fix it yourself: add and remove works, merge duplicates, correct your names, and say where you work now."
tags: ["fixing"]
synonyms: ["author profile", "claim profile", "merge profiles", "alternate names", "wrong works", "ORCID", "link ORCID", "connect ORCID", "sync ORCID", "import from ORCID", "claim verification", "change email", "new email", "lost email", "email never arrives", "no login email", "verification email not received", "log in with ORCID", "current institution", "new job", "changed jobs", "moved university", "where I work now", "unclaim", "remove claim", "wrong profile claimed"]
card: "No ticket needed — claim it and fix it yourself: works, name variants, merged twins."
---
Your author profile is the big self-serve case in OpenAlex: you don't need to file a ticket — claim the profile and fix it yourself. This page is the recipes; the full story (everything you can change, how curations work, the API) is in the [Authors fixing-errors reference](/access/fixing-errors/authors/).

> [!claude]
> You can do the whole cleanup in conversation: *"Make my OpenAlex author profile accurate"*, with your CV or publication list attached. It claims the profile if you haven't, reads it work by work, and proposes what to add and remove. Expect it to ask you about lookalikes: byline searches turn up other researchers who share your surname and initials. Walkthrough: [Fix Your Profile with Claude](/tutorials/fix-your-profile/). Set up once: [Using OpenAlex with an AI assistant](/how-to/ai-assistants/).

## How do I claim my profile?

1. Sign in at [openalex.org](https://openalex.org) (create a free account if you don't have one).
2. Open your author page ([finding your author ID](/how-to/finding-openalex-ids/#how-do-i-find-my-author-id)).
3. Click **Claim**.

**With a university email, your claim is usually approved right away.** This works when your account has a verified email from a university, a research institute or a government agency.

**Some universities need one more check.** The claim window then shows **Check my email**. Click it, and we compare your email with the profile. The profile must be at that university now. You get an answer in a few minutes. At these universities the email alone isn't always enough. If it isn't, the claim window then asks for one of your papers instead (**Check my email** doesn't come back for that profile): use one of the other ways below.

**Add your university email, even if you use another email.** Your account can have more than one email. Keep your current email, and add your university email in [Settings](https://openalex.org/settings). We send a link to that address. Click it, then claim your profile. This is by far the easiest way.

**Or link your ORCID.** If the profile shows your ORCID iD, click **Link your ORCID** in the claim window and sign in to ORCID. Your claim is approved right away. Linking your ORCID in Settings does the same, with no claim window ([how](#how-do-i-link-my-orcid)).

**The profile doesn't show your ORCID iD?** We take the iD from the records of your works, so it has to be there first. If the works on the profile are your own deposits (on Zenodo, Figshare or a similar repository), edit each one, add your ORCID iD to your name, and save. Once the updated records reach us, usually within a week, the profile shows your iD and **Link your ORCID** approves your claim. It needs the name on your deposits to match the name on your ORCID record, and the deposits to be at least half of the profile's works. A journal article's record belongs to its publisher: only they can add your iD to it.

**No university email? Send one of your papers that shows your email.** The paper must be on the profile you are claiming, and it must list the email address of your OpenAlex account. Its DOI is enough.

- ✓ A paper or preprint (for example on arXiv) on this profile that lists your email
- ✗ A web page alone, even your page on a university's website: anyone who can edit a page can put any name on it
- ✗ A page that shows your name but not your email
- ✗ A file you deposited yourself on Zenodo, Figshare or OSF, even if it shows your email: anyone can deposit a file under any name
- ✗ A paper that is not on this profile

**Why your email, and not your name?** Anyone can type any name into an OpenAlex account. Your email is the only thing we have checked. So the paper must show that exact email.

We check every link automatically and answer in a few minutes. If we can't approve your claim, we tell you what is missing, by email and on the profile page. You can send a new link at any time. Once approved, you own the profile.

## How do I link my ORCID?

1. Sign in at [openalex.org](https://openalex.org) and open [Settings](https://openalex.org/settings/profile).
2. In the ORCID row, click **Link ORCID**.
3. Sign in to ORCID. You come back to Settings, where the row shows your iD and **✓ Linked**.

If an OpenAlex profile carries your iD, we claim it for you. Linking doesn't import works from your ORCID record: [add and remove works](#how-do-i-add-or-remove-works) yourself, as with any claimed profile.

To unlink, use the **⋮** menu next to **✓ Linked**. Your claimed profile stays yours; to give it up too, [unclaim it](#how-do-i-unclaim-a-profile).

## How do I unclaim a profile?

1. Sign in at [openalex.org](https://openalex.org) and open [Settings](https://openalex.org/settings/profile).
2. In the **Author profile** row, open the **⋮** menu next to **✓ Claimed** and choose **Unclaim**.
3. Confirm. The profile is no longer yours to fix, and the row offers **Claim profile** again.

You can then claim the right profile, or this one again later.

**We claimed a profile for you that isn't you?** Linking your ORCID claims the profile that carries your iD. Sometimes that profile mixes your works with those of another researcher who has the same name, and shows their institution. If some of its works are yours, you can keep it instead: remove the works that aren't yours ([how](#someone-elses-works-are-on-my-profile-how-do-i-split-them-out)), and what's left is your profile. If none of them are, unclaim it. Unlinking your ORCID alone doesn't unclaim the profile.

## How do I change the email on my account?

Your claimed profile belongs to your OpenAlex account, not to one email address, so it moves with you when you change jobs.

1. Sign in and open [Settings](https://openalex.org/settings/profile). Under **Emails**, click **Add email** and enter the new address.
2. Click the link we send to that address.
3. In the **⋮** menu next to the new address, choose **Make primary**. You can then remove the old one.

Your claim, API key and saved searches stay as they were.

**Lost access to your old email?** If you linked your ORCID to your account, choose **Log in with ORCID** on the [login page](https://openalex.org/login), then add your new email as above.

**Already made a second account with the new email?** An address can be on only one account, so keep the account that holds your claimed profile and delete the other one. Usually that means: sign in with the new address and delete that account in [Settings](https://openalex.org/settings/profile) (**Delete account**; it takes that account's own claim, saved searches, curations and API key with it). Then add the address to the account that holds your profile. If the new account is the one that holds your profile, do it the other way round: delete the old account, then add the old address to the new one.

**Our email never arrives?** Our login and verification links come from support@openalex.org. Look in spam, junk and any quarantine folder. University mail servers sometimes hold or refuse mail from outside: ask your IT department to allow mail from support@openalex.org and to look for ours in their mail logs and quarantine. To get a new link, enter the same address on the [login page](https://openalex.org/login) again: we send one even if the address was never confirmed, and clicking it confirms the address. If that address is on a second account, the same link signs you in to it, so you can delete it as above.

## How do I add or remove works?

On a profile you've claimed, add missing works by searching titles, pasting DOIs or OpenAlex IDs, or uploading your CV (we'll match the works in it). Remove works that aren't yours individually or in bulk. Changes are [curations](/data/curations/), applied at the next data refresh — typically live within about two days ([what updates when](/how-to/when-corrections-go-live/)). A work that isn't in OpenAlex at all can't be added this way; [here's how to get it in](/how-to/getting-indexed/#how-do-i-get-my-own-paper-report-or-book-into-openalex).

## How do I merge duplicate profiles?

If your works are spread across two profiles and you've claimed one: add the other profile's works to yours (the CV upload makes this fast). Once its last work has moved, the emptied profile is deleted (unless someone has claimed it): its page then says "not found", and it doesn't redirect to yours. There's no separate merge button; moving the works is the merge. Step by step, button by button: [Merge Duplicate Profiles](/tutorials/merge-duplicate-profiles/). [More on what happens to an emptied profile](/how-to/when-corrections-go-live/#what-happens-to-a-duplicate-profile-after-i-move-its-works).

## Someone else's works are on my profile. How do I split them out?

Remove them. A removed work leaves your profile for good, but it isn't moved to anyone else's automatically: author matching only runs on new works. If you know whose works they are, their author can add them to their own profile once it's claimed. [More on removed works](/how-to/when-corrections-go-live/#what-happens-to-a-work-i-remove-from-my-profile).

## Alternate names

The alternate names on a profile are the name variants that appear on its linked publications — "K Demes", "Kyle W. Demes", "Kyle Demes". They're derived from the works, so they update automatically when you fix which works belong to you. If a name variant on your profile simply isn't you, remove that name directly — doing so detaches every work carrying it.

## I removed a name (or a work) and an institution disappeared. Why?

Because a profile is built from its works. The institutions, topics, alternate names, and citation counts on a profile aren't stored separately — they're computed from whatever works are attached. Remove a work, and anything that work alone was contributing (an affiliation, a topic) goes with it; remove a name variant, and every work printed under that name goes, along with their affiliations. Institutions still supported by the works you keep stay put. This is the intended behavior, not a side effect: on a profile, **you edit the works, and almost everything else is a result.** (You set three things yourself: your display name, your ORCID and your [current institution](#how-do-i-set-my-current-institution).) So if something on your profile looks wrong, the question to ask is "which work is bringing this in?" and fix that work. (A wrong institution on a work that *is* yours is an [affiliation fix](/how-to/fixing-affiliations/), not an author fix.) The longer explanation: [Authors § A profile is built from its works](/data/authors/#a-profile-is-built-from-its-works).

## How do I set my current institution?

Your profile can say where you work now, on the line under your name. It's empty until you or your institution sets it: OpenAlex never fills it in from your papers.

1. [Claim your profile](#how-do-i-claim-my-profile) if you haven't, and open it while signed in.
2. Under your name, click **Where do you work now?**
3. Type your institution's name, pick it from the list, and click **Save**.

If your account has an institution, your page may ask about it instead (**Do you work at Example University now?**): click **Yes** to set it, or **Somewhere else** to choose another.

You can choose any institution in OpenAlex, even one that is on none of your papers. More than one job? Click **Add another**. A profile can have up to 10.

**To remove one,** click the trash can next to it. If you've changed jobs, remove the old one and add the new one.

**It shows the next day.** Until then only you see it, marked **pending** (or **removal pending**), and **Cancel** takes it back.

**Is it there already?** When you signed up, or in [Settings](https://openalex.org/settings/profile), you may have told us your institution on a page that said "We'll show this on your author profile". That answer goes on your profile by itself once you've claimed it, and changing it in Settings changes your profile too. If you answered before the page said that, we don't show it unless you say so.

**Your institution may set it for you.** Curators at a [member institution](/access/pricing/) can add or remove their own institution on their people's profiles. Your own edit always wins: if you remove an institution, they can't put it back, and if you add one, they can't take it off.

**This is not your "Last known institution".** That one comes from your most recent papers, and you can't edit it directly ([how the two differ](/data/authors/#current_institutions)). If it's wrong, see [I removed a name (or a work) and an institution disappeared](#i-removed-a-name-or-a-work-and-an-institution-disappeared-why). To set your current institution with code, see [Author Curation](/api/author-curation/#modify-current_institutions).

## How do I set or correct my ORCID?

This is the ORCID shown on your author page, which is separate from the one [linked to your account](#how-do-i-link-my-orcid). Claim your profile, then set the ORCID through the [curation API](/api/author-curation/#modify-orcid) with `property: "orcid"`: `replace` to set it, `remove` to detach one that is not yours. There is no button for it on the website yet. The change shows within about two days, and the new primary appears in [`observed_orcids`](/data/authors/#observed_orcids) right away, even before any work carries it.

Know what it does before you reach for it. It records the ORCID on your profile and makes it your match key for *future* works. It does not move works already sitting on another profile, pull in missing works, or merge duplicates; those are fixed by [adding and removing works](#how-do-i-add-or-remove-works). Why ORCID works this way, and why a profile often has none: [ORCID](/data/authors/orcid/).

## A paper shows the wrong ORCID for me. Can I fix it?

Not in OpenAlex, for now. The ORCID on a work (`raw_orcid` on the authorship) is the publisher's record: they collected it at submission and deposited it with the paper, and OpenAlex reports it as deposited, right or wrong. The fix is with the publisher, who can update the metadata at Crossref or DataCite; OpenAlex picks up the corrected record when that work is next refreshed.

What you can do here: if the wrong ORCID has landed on your *profile*, remove it as above; if the work is not yours at all, remove the work. Either way the profile stops carrying that ORCID. How wrong ORCIDs get onto papers in the first place: [ORCID § Why an ORCID can be wrong](/data/authors/orcid/#why-an-orcid-can-be-wrong).

## Can Claude fix my profile for me?

Yes, and it's the shortest path. Add the [AI agent connector](/access/connector/) once, then say *"Make my OpenAlex author profile accurate"* and attach your CV or publication list. Claude claims the profile if you haven't, searches for works you're missing under your name variants and ORCID, shows you the byline, affiliation and co-authors behind each candidate, and asks about the ones that don't obviously fit before submitting anything. Expect that question: name searches turn up other researchers who share your surname and initials, and only you can tell them apart. Walkthrough: [Fix Your Profile with Claude](/tutorials/fix-your-profile/).

Any other agent can do the same through the curation API, which authenticates with just your [API key](/api/authentication/): see [Using AI agents](/access/fixing-errors/authors/#using-ai-agents) for a ready-made prompt and [Author Curation](/api/author-curation/) for the mechanics.

## Can I fix a profile that isn't mine?

Yes, if you're an owner or curator of a [member institution](/access/pricing/)'s organization on OpenAlex and it is the person's last known institution: open their author page while signed in, and the editing tools are there. You can also [set your institution as their current one](/access/fixing-errors/authors/#set-your-peoples-current-institution). What the researcher has changed themselves stays as they left it ([who, whose profiles, and limits](/access/fixing-errors/authors/#fixing-a-profile-that-isnt-yours)).

Otherwise no: claiming is for your own profile only. To see which of your institution's researchers have claimed theirs, filter authors by [`is_claimed`](/data/authors/#is_claimed). The quickest fix is for the researcher to claim their profile and correct it: send them this page. If they can't, [send us a ticket](https://openalex.org/contact) with the profile's OpenAlex ID and the works that are wrong or missing: we check each change against the record, and make the ones we can confirm. See [the reference](/access/fixing-errors/authors/#fixing-a-profile-that-isnt-yours) for how to find your institution's unclaimed profiles.
