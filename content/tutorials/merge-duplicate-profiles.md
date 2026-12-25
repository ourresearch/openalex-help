---
title: "Merge Duplicate Profiles"
updated: 2026-12-25
subtitle: "Your works are split across two author profiles? Claim one and move the other's works onto it, step by step."
description: "A click-by-click walkthrough of merging duplicate OpenAlex author profiles on openalex.org: claim the profile you keep, add the duplicate's works by search or CV upload, and check that the emptied duplicate is gone."
tags: ["recipes"]
card: "Two profiles for one person? Claim one and move the other's works onto it."
---
Sometimes OpenAlex splits one researcher across two or more author profiles: a name written two ways, a move to a new institution, papers that carry no ORCID iD. This tutorial walks through merging them yourself on [openalex.org](https://openalex.org), from claiming your profile to checking that the duplicate is gone.

**There's no merge button: moving the works is the merge.** You claim the profile you want to keep, add the other profile's works to it, and once the other profile has no works left, it is deleted.

If you help researchers with their profiles (in a library or a research office), send them this page: each researcher claims and merges their own profiles. [Helping researchers at your institution](#helping-researchers-at-your-institution) has what you can do yourself.

## Before you start

- **An OpenAlex account.** Sign up for free at [openalex.org](https://openalex.org).
- **Your profiles.** Start typing your name in the search box at [openalex.org](https://openalex.org) and open each profile that is you: the works, institutions and co-authors tell you which ones. Each profile's address ends with its author ID, such as `A5086928770` ([finding your author ID](/how-to/finding-openalex-ids/#how-do-i-find-my-author-id)).
- **Which profile to keep.** An account can claim one profile, so if you've already claimed one, keep that one. Otherwise keep the one that's easiest to claim (the next step shows how), usually the one with the most works.

## Step 1: Claim the profile you keep

1. Sign in at [openalex.org](https://openalex.org).
2. Open the profile you're keeping and click **Claim** near the top of the page.
3. The **Claim this profile** window shows the quickest way to prove the profile is yours:
   - **Your account has a university email** (from a university, research institute or government agency): click **Claim this profile**, and it's approved right away. At some universities the button is **Check my email**, and you get an answer in a few minutes. Don't have one on your account yet? **Add a university email**: you can keep your current email too.
   - **The profile shows your ORCID iD:** click **Link your ORCID** and sign in to ORCID. Approved right away.
   - **Otherwise:** send a link to one of your papers on this profile that shows your account's email address (its DOI is enough). We check it automatically, usually within a few minutes.

Once your claim is approved, the profile is yours to edit. The full rules, and what to do if a claim isn't approved: [How do I claim my profile?](/how-to/fixing-authors/#how-do-i-claim-my-profile)

Claim only the profile you keep. A profile that someone has claimed, or asked to claim, is kept even when it's empty.

## Step 2: Look at the duplicate's works

Open the duplicate profile in another browser tab. Its works list is what you are going to move.

Read through it first. If some of those works aren't yours, leave them where they are: you move only your own. (A duplicate that still has someone else's works on it then stays, as that person's profile.)

## Step 3: Add the duplicate's works to your profile

Go back to the profile you claimed. Above its works list, click the **+** button (**Add works**). It offers two ways to add works: **Add from search** and **Add from CV**. Use whichever suits you, or both.

### Add from search

**Add from search** opens a window that starts searching straight away for works bylined with your profile's name, trying name variants, initials and word orders. The results are in two tabs, **Not in profile** and **Already in profile**. Each result shows its title, your name as printed on the work ("by ..."), the journal or other source, and the year.

1. In **Not in profile**, tick each work that is yours. The duplicate's works are usually here.
2. If the duplicate uses another form of your name (a former surname, another transliteration, a middle initial), type that name in the search box and press Enter.
3. To find one particular work, paste its DOI or OpenAlex work ID (such as `W2741809807`), or type its title in quotes.
4. Click **Add works** at the bottom of the window (beside the number of works you've selected).

Sometimes a DOI search says **"We found that work, but we couldn't confidently match your name in its author list"**. That work can't be added from the website; you can still add it with the API or an AI assistant: [how to claim a work](/api/author-curation/#claim-a-work).

### Add from CV

**Add from CV** reads your CV or publication list and finds the works in it.

1. Drag your file into the window, or click **browse**. It takes .txt, .pdf, .doc and .docx files.
2. Click **Parse publications**. Matching a long list takes a while. If it takes more than 5 minutes, split the list into smaller files of about 50 entries each and upload them one at a time.
3. The results come in three tabs:
   - **Add**: works we found in OpenAlex that aren't on your profile yet. The duplicate's works land here. Where we can tell which author on a work is you, your name is already selected and the work is ticked. Otherwise, click your name under **Select your name on this work:** (if it isn't there, click **Show all authors**).
   - **Already matched**: works that are on your profile already.
   - **Not found**: entries we couldn't find in OpenAlex. A work that isn't in OpenAlex at all can't be added this way: [here's how to get it in](/how-to/getting-indexed/#how-do-i-get-my-own-paper-report-or-book-into-openalex).
4. Click **Add works**. Each work you added now says **Curation request submitted**.

You can add up to 1,000 works in 24 hours.

## Step 4: Check what's waiting

Each work you add is a [curation](/data/curations/): a recorded change that waits for the next data refresh. Until then it is pending.

Above your works list, the **pending** button shows how many changes are waiting. Click it to see each one. Added one by mistake? Click **Cancel** beside it while it is still pending.

## Step 5: Check the result

Changes are typically live within about two days ([what updates when](/how-to/when-corrections-go-live/)). Then:

- **Your profile** lists the works you moved, and its works count has gone up.
- **The duplicate** is gone once its last work has moved: its page says "not found". It doesn't redirect to your profile, so update any links you keep to its old ID.
- **Duplicate still there a few days later?** Some works are probably still on it. Open it, look at what's left, and add the ones that are yours. [What happens to an emptied profile](/how-to/when-corrections-go-live/#what-happens-to-a-duplicate-profile-after-i-move-its-works).

Three or more profiles? Do the same for each duplicate: claim one profile and move the works from all the others onto it.

## Someone else's works on your profile?

That's the opposite problem, and the opposite fix: select those works in your works list and click the trash-can button (**Remove works**). A removed work leaves your profile for good, but it isn't moved to anyone else's automatically. [More on splitting a profile](/how-to/fixing-authors/#someone-elses-works-are-on-my-profile-how-do-i-split-them-out).

## Helping researchers at your institution

Claiming is for your own profile only, so staff can't merge profiles for researchers themselves. What helps most is getting researchers to claim their profiles and fix them: send them this page. If a researcher can't, [send us a ticket](https://openalex.org/contact) with the OpenAlex IDs of both profiles: we check that they're the same person before we join them.

To see which profiles at your institution nobody has claimed yet, use the [`is_claimed`](/data/authors/#is_claimed) filter, with your institution's ID in place of `I136199984`: [`/authors?filter=last_known_institutions.lineage:I136199984,is_claimed:false`](https://api.openalex.org/authors?filter=last_known_institutions.lineage:I136199984,is_claimed:false). More in [Fixing a profile that isn't yours](/access/fixing-errors/authors/#fixing-a-profile-that-isnt-yours).

## Other ways to do it

- **In conversation with Claude.** The [AI agent connector](/access/connector/) looks for other profiles with your name that may be duplicates of you and moves their works once you've confirmed them: [Fix Your Profile with Claude](/tutorials/fix-your-profile/).
- **With a script or another AI agent.** Every step above is a curation you can submit with the [Author Curation API](/api/author-curation/).
