---
name: announce
description: >-
  Write the posts that announce a release, a launch or an article — Hacker News, Reddit,
  LinkedIn, X, Bluesky and dev.to/Medium cross-posts — from one source of truth, each
  checked against its channel's mechanical rules; and replies in threads that already
  ask about the problem the product solves. Use when the user wants to announce or
  promote something they shipped, asks for a Show HN, a LinkedIn post, a thread, a
  Reddit post or a dev.to copy, or says "write a launch post", "announce the release",
  "where should I announce this", "find threads to answer", "reply on the forum",
  "תכתוב פוסט", "הכרזה על הגרסה", "טיוטה ללינקדאין", "איפה לפרסם", "תענה בפורום". It
  writes drafts into the hub's campaigns folder (a git-excluded one when there is no
  hub); it posts only when the user asks, one confirmed post at a time, through a browser
  they are already signed in to — and never signs in or creates accounts. It does not
  write store listings (store-metadata-writer) or the article itself.
---

# Announcing something you shipped

The work is the same every time and goes wrong in the same places: a title one channel
cuts, Markdown another prints literally, a cross-post that competes with its own original
in search. This skill writes every channel's draft from **one source of truth**, then
checks the drafts mechanically before anyone pastes them.

Two modes. **A new post** — the workflow below. **A reply in an existing thread** —
answering people who already asked about the problem the product solves; it has its own
section, [Replying in an existing thread](#replying-in-an-existing-thread), and shares
steps 3–6 with the first.

## Prerequisites

- **Tools:** Python 3 (the checker is stdlib only). Network only for `--links`.
- **Credentials:** none. Nothing here logs in: the optional publish step works only in
  a browser where the user is already signed in to the channel.
- **Browser (optional, step 6 only):** Claude in Chrome or the desktop app's built-in
  browser pane.
- **Hub (`$APP_HUB`):** optional — where the drafts live, in `campaigns/` (see the hub
  contract, `docs/contracts/hub.md`), and an app's `profile.md` there is a good source of
  truth. Without a hub the drafts go to a git-excluded `launch/` in the repo.
- **Other tracks:** none required. With `writing-track` installed, `writing-style` is read
  before every draft, short ones included (step 3): a short post is where hype and machine
  rhythm slip in most easily.

## Workflow

### 1. Name the source of truth, and read it

One of: a `CHANGELOG.md` section, a published article, an app's `profile.md`, a README.
**Every claim in every draft must be in that source.** Numbers are recounted from disk,
never copied from an earlier post — a count that moved since (skills, tracks, versions)
is the commonest wrong fact in an announcement. If something the post needs is not in
the source, ask; do not supply it.

**A feature list is made from the thing itself, not from the article.** An article
covers what it was about; the post lists what ships. Walk the repo's skill or feature
index (and, for a capability that sells, the skills behind it) and check the list in the
draft against it. On the App Factory launch the licence-key paywall — Lemon Squeezy,
Keygen or Gumroad, then part of `macos-direct-distribution` — was missing from every draft
because the article predated it, and the owner had to point it out.

**What the owner says about themselves comes from the owner.** What it cost them to
build, why they give it away, how long it took — ask; never write it on their behalf.

### 2. Agree the plan with the owner

- **Which channels, and in what order.** See [references/channels.md](references/channels.md)
  for what each one is for. The usual order: the canonical page exists first (the blog
  post, the release notes), then the launch channel, then cross-posts days later.
- **Which accounts exist.** A channel with no account, or a brand-new one, has almost
  no reach; say so rather than writing a thread nobody will see.
- **The canonical URL** — the one page every draft points back to.

### 3. Write the drafts where they will be kept

**Read `writing-style` (writing-track) before drafting**, Parts A and C, when the track is
installed: the craft every post here is written to. The channel rules below are this skill's.

**With a hub (`$APP_HUB` set),** a campaign folder in it — the hub contract's
`campaigns/`. Pick the one that matches what is announced:

| announcing | folder |
|---|---|
| an app | `$APP_HUB/<slug>/campaigns/<campaign>/` |
| a project that is not an app (a tool, a library) | `$APP_HUB/<area>/<project>/campaigns/<campaign>/` |
| several projects at once | `$APP_HUB/<area>/campaigns/<campaign>/` |

`<campaign>` names what and when — `launch-2026-10`, `v0.7.0`. `<area>` is the owner's
grouping for non-app projects (`3-oss`, say): if the hub has one, use it; if not, ask
rather than invent one. Share images go in the project's `media/social/`. The hub is
private and in git, so the drafts are committed there — **in the hub's own terms, from a
session standing in the hub or as an exact-path commit**, never by sweeping it.

**Without a hub,** `launch/` at the repo root, excluded in **`.git/info/exclude`** — not
`.gitignore`, which is committed and in a public repo announces the folder's existence:

```bash
mkdir -p launch && grep -qx 'launch/' .git/info/exclude || echo 'launch/' >> .git/info/exclude
```

File names are how the checker knows the channel:

| file | channel |
|---|---|
| `hn-title.txt`, `hn-comment.txt` | Hacker News |
| `x-thread.txt`, `bluesky-thread.txt` | X, Bluesky — posts separated by a line holding only `---` |
| `linkedin*.md` | LinkedIn — the post, then `---`, then the first comment |
| `reddit*.md` | Reddit — first line is the title |
| `crosspost-<slug>.md` | dev.to / Medium — front matter first |
| `reply-<venue>-<slug>.md` | a reply in an existing thread — `<!-- Thread: <url> -->` first ([Replying](#replying-in-an-existing-thread)) |
| `README.md` | what each file is, where it goes, when — the notes, never the status |

**A draft holds only what is pasted**, plus one status line as an HTML comment, which the
channel never sees and a hub's stats reader counts:

```
<!-- Status: draft -->
<!-- Status: scheduled 2026-10-22 08:30 -->
<!-- Status: posted 2026-10-20 · https://… -->
```

A file that goes to more than one channel names it: `<!-- Status (medium): posted … -->`.
How-tos, headings and "first comment:" labels go in the folder's `README.md`, not in the
draft — around the post they are Markdown the channel would print.

**The order a post is built in** — learned from the owner's edits to the App Factory
LinkedIn post, each of which moved the draft toward it:

1. **The reader's pain, in concrete steps.** Not "shipping is hard" but the steps
   themselves: *"Finishing an app's code is only half the way to the stores. Then come
   signing, compliance, screenshots in every language, store copy, two listings, the
   release — and again for every version."*
2. **What the thing is, end to end — as the main point.** One sentence that says it does
   the whole of what the pain listed (*"from the code to a live app, start to finish"*),
   right after the pain, before any backstory.
3. **The details** — the complete feature list (step 1), the limits, where it stops on
   purpose.
4. **The author's why, later.** The motivation (*"one big instructions file stopped
   holding at my third app"*) explains the thing; placed first, it buries what the thing
   is under the author's story.
5. **What it cost, and that it is given away** — *"building it was a big investment on
   my part, and I've released it as open source"*, in the owner's words. On LinkedIn, X
   and general subreddits only; on Hacker News and in technical communities
   (r/ClaudeCode and the like) it reads as marketing — leave it out there.
6. **An explicit invitation to take part**, last: try it, fork the repo, improve it. On
   Hacker News, *"pull requests that improve a skill are welcome"*, beside asking where
   it gets in the way.

A post written as a lesson (a technical subreddit's "three things I learned") keeps its
lesson first, as references/channels.md says; the invitation still closes it.

**Voice — how a post sounds, on every channel.** The order above can be right and the
post still read like a press release; on the App Factory launch the first X thread did,
and the owner asked for it "more human, fitting X".

- **Say it the way the author would say it to a colleague:** first person, short
  sentences, plain words, one idea per sentence.
- **Concrete over abstract:** the actual step, file or failure (*"the agent offered me an
  Android deploy while I was editing a website"*), never the category ("context issues").
- **No marketing words** — the list is `writing-style`'s `human-voice.md` reference, and the
  manner is the voice card of the product's family (`voice-families.md`) — no exclamation marks, no rhetorical questions stacked for effect.
- **Honest about limits and cost.** One sentence of the author's own investment where the
  channel allows it (references/channels.md says where).
- **Read it aloud.** A sentence nobody would say out loud is rewritten.

Before and after, the opening of that X thread:

> *Before:* Finishing an app's code is half the way to the stores. Then: signing,
> compliance, screenshots in every language, store copy, two listings, the release.
> Every version again. I turned all of it into Claude Code skills. A big investment to
> build, now open source: App Factory.
>
> *After:* Shipping an app is weird. You finish the code and you're halfway there.
> Signing. Compliance. Screenshots in every language. Store copy. Two store listings.
> The release. Then again next version. So I turned the whole thing into Claude Code
> skills. Now open source 👇

Same facts, same order; the second is how a person talks. Each channel's own register is
in [references/channels.md](references/channels.md).

Shape each one to its channel (references/channels.md): plain text where Markdown is not
rendered, the link where the channel expects it, absolute URLs everywhere — a relative
link points nowhere once the text leaves its own site.

### 4. Check them

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/announce/scripts/check_drafts.py <drafts-folder> --links
```

Fix every ✗. A ⚠ is a convention, not a rule — say which ones you are keeping and why.

### 5. Hand over

Tell the owner, per file: where to paste it, which field is which, and when. Then ask how
it gets published:

- **(a) The owner pastes it** — the default. The skill stops at the draft.
- **(b) Claude posts it, in a browser the owner is signed in to.** Only on their request.
  Ask which browser they are already signed in to — their own Chrome through **Claude in
  Chrome**, or the **built-in browser pane** of the desktop app — and follow that
  browser's own instructions before the first browser step.

### 6. Publish — only if the user asks, and only with a yes per post

**Never sign in, type a password, create an account or accept terms for the user.** If a
channel shows a login page, a consent wall or a new-account flow, stop, ask the user to
do it themselves, and continue once they say it is done.

Per post, one at a time:

1. **Fill the composer** with the checked draft — exactly the file's text, nothing
   rewritten on the way. Attach the image if there is one (the lessons in
   [references/channels.md](references/channels.md#posting-by-browser) save time here).
2. **Show the user the final text and a screenshot** of the filled composer, and ask for
   a yes for **this** post.
3. **Post only after that explicit yes.** A yes for one post does not carry to the next,
   or to its own first comment — unless the user said so for both at once.
4. **Add the first comment** where the channel's convention puts the link there
   (LinkedIn), with its own yes as above.
5. **Verify** that the post and the comment are visible on the live page, rendered as
   intended — paragraphs, direction, link.
6. **Record** it in the draft's own status line — `<!-- Status: posted <date> · <url> -->`
   in place of `draft` or `scheduled` — and commit it, when the drafts are in the hub. The
   line in the file is the record, not the README: it is what a hub's stats reader counts,
   and a posted draft that says nothing about being posted is the one that gets posted
   twice.

If anything on the page differs from what the user approved — the composer cut the text,
an image failed, the channel asks for something new — stop and show them; do not adjust
and post.

## Replying in an existing thread

A new post announces; a reply helps someone who already asked. Mentions on other sites
are what puts a name in front of people and in front of the models that answer them — a
brand a model already knows gets written into the searches it runs (arXiv 2610.15033).
The reply earns that only if it would be a good answer with the product left out.

### R1. Find the threads

Where the pain is asked about, **open** (not locked, closed or archived), and **recent
enough** that someone still reads it — or old but still ranking, with an answer that has
gone stale (an answer that names a workaround the current OS no longer has is the best
kind of opening).

| where | how |
|---|---|
| Stack Exchange sites | the API: `api.stackexchange.com/2.3/search/advanced?site=<site>&q=<words>&fromdate=<unix>&sort=activity` — one call per site; `closed`, `answer_count`, `view_count` and `last_activity_date` are in the result |
| Discourse forums | `https://<forum>/search.json?q=<words>`, then `https://<forum>/t/<id>.json` for one thread — `closed`, `archived`, `posts_count`, `last_posted_at` |
| Reddit | refuses automated reading (the JSON API and old.reddit both); the owner searches it by hand |
| anything else | the site's own search, read in the browser |

**Pick the thread by what it asks.** Best: a thread that asks outright for an
alternative or a workaround. Where people are still trying to fix the original tool,
help with *that* first — and leave the product out, or skip the thread: a product pitch
in a troubleshooting thread reads as thread-jacking. Record the shortlist (URL, what it
asks, open or not, why it fits) in the campaign's `README.md`.

**Read the venue's rules before drafting** — self-promotion, affiliation, AI-written
content, links for new accounts. What each venue was found to require is in
[references/channels.md](references/channels.md#replies-in-existing-threads); a venue not
there is read fresh, and added.

### R2. Draft each reply

One file per reply, `reply-<venue>-<slug>.md`, in the same campaign folder (step 3); the
first comment names the thread, the second is the status:

```
<!-- Thread: https://… -->
<!-- Status: draft -->
```

- **Complete without the product.** The steps, the command, the setting — the asker can
  solve it from the reply alone. The product is one line at the end, never the answer.
- **The rules of Voice above, stricter.** A member answering a question, not a vendor:
  no marketing words, no feature list, no price.
- **One disclosure line at the end** — *"Disclosure: I make X, a … that does this from a
  window."* — and **what was and was not tested on real hardware**: *"those steps follow
  the 25.10 docs; I haven't run them on a TrueNAS box myself."* Where the venue asks
  about AI help, one line saying so, the tool named.
- **Every command was run, or the reply says it was not.** A venue that allows AI help
  holds the poster responsible for its correctness.
- **Never near-identical replies across venues.** Each is written for its thread — the
  asker's words, the platform's paths, the venue's version. The checker warns on long
  shared passages.
- **Links refused, or not yet allowed for a new account:** name the product without a
  URL. Never obfuscate a link (`example[dot]com`, spaces, a shortener) — that is what a
  spam filter and a moderator both look for.
- **One account, few product mentions.** If most of an account's answers name the same
  product it is treated as spam even when disclosed. Space them out; let some answers
  name no product at all.

The checker (step 4) reads `reply-*.md` too.

### R3. Publish — the owner's yes per reply

Step 6 applies as written, per reply: the browser the owner is already signed in to,
the filled composer and its screenshot shown, posted only on a yes for **this** reply.
**Never solve a CAPTCHA** (a "post" that asks for one is the owner's tick) **or pay** —
a paid review queue or a priority listing is offered to the owner, never bought.

After posting, **read the rendered post**: code blocks rendered as code, links (or their
absence where links were refused), the disclosure line present. Then record it in the
draft's status line:

```
<!-- Status: posted 2026-12-11 · https://… -->
<!-- Status: posted 2026-12-11 · https://… · pending approval -->
```

A venue that holds new accounts' posts for a moderator gets the second form, and the URL
of the thread when the post has none yet. Look again a few days later and update it — a
reply that was rejected is recorded as such, not left pending.

## Report

Given at the hand-over (step 5), and again after a post goes out, in the conversation, in
the owner's language.

- **Read** — the named source of truth, with its commit or URL; the skill or feature index
  the list was checked against; what the owner said about themselves; for a reply, the
  thread and its venue's rules.
- **Wrote** — each draft file in the campaign folder, its channel and its status line; the
  folder's `README.md`; after publishing, the status line set to `posted` with its URL.
- **Decided** — the channels and their order; what opens each post; where the owner's cost
  line was left out; each ⚠ from `check_drafts.py` that was kept, and why; threads
  shortlisted and threads skipped.
- **Sources** — each claim and number: the line of the source it stands on, numbers
  recounted from disk; each command in a reply: run, or said not to have been.
- **Open** — drafts not yet posted, and who posts them; channels with no account; replies
  pending a moderator; a claim the source lacks, asked of the owner.

The same entry is appended to `<slug>/content-log.md` in the hub when the campaign is one
app's, and to a `content-log.md` beside the drafts when it is about no one app or there is
no hub.

## Boundaries

- **Posts only when asked, one confirmed post at a time.** A post in someone's name is
  public and permanent, so each one waits for the user's explicit yes on the exact text.
  Only through a browser the user is already signed in to; no API calls.
- **Never signs in or creates accounts.** No passwords, no sign-up, no accepting terms —
  a login page means the user signs in themselves.
- **Never invents.** No metric, user count or quote that is not in the source.
- **Does not write the thing announced** — the article, the release notes, the store
  listing (`store-metadata-writer`) are written first, elsewhere.
- **Replies help first.** A reply that is not a complete answer without the product is
  not posted; affiliation is always disclosed; no second accounts, no CAPTCHAs, no
  paid placements.
- **Does not chase reach.** No vote requests, no reposting the same link to the same
  community — both are punished by the channels that matter.
