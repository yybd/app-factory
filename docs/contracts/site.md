*English · [עברית](site.he.md)*

# The website — what is actually required

**The short answer: a URL that resolves.** Both stores demand a privacy-policy URL before
they will accept a submission, and a dead one fails review. Where that page is hosted is
nobody's business but yours.

**A studio with no website is a normal case,** and the factory treats it as one. Nothing in
the mechanics needs a site, and no shipping skill requires one — they require the *URL*,
which is declared once in the hub's `DATA.md` and reused for every app.

---

## The three ways to satisfy it

| | What it costs | What it gives |
|---|---|---|
| **A page anywhere** — a static host, a gist, a docs page | minutes | the store accepts the submission. Nothing more |
| **A website repo, registered as `$SITE`** | a repo and its own skills | per-app pages, a catalogue, product sites — and the media and copy come from the hub rather than being rewritten |
| **A product site per app** | one cluster per app | a domain of its own, translated, with its own legal pages |

The factory does not prefer any of them. It only needs to be told which URL to put in the
listing.

---

## `$SITE` — when you do have a website repo

Mark it in the registry:

```json
"my-site": { "root": "web/my-site", "role": "the website", "site": true,
             "tracks": ["web-track", "design-track", "writing-track"] }
```

That flag is the whole mechanism. `deploy.py` then writes `$SITE` into the machine's
environment beside `$APP_HUB` and `$KEYS_ROOT`, and the skills that hand work off to a
website name it rather than guessing.

**Marked by a flag and not by a role string**, deliberately: a guess here would point
release work at the wrong repo, and a wrong guess in that direction is expensive.

**Without the flag, `$SITE` is simply unset** and every skill that mentions a website says
what to do instead.

---

## What lives in the site repo, and why it is not shipped

A website's own skills — building a page for an app, translating a cluster, writing a
reference page — are **local to that repo** and are not part of the factory. That is the
rule from `docs/skills/1-skill-placement` (in RepoGuards) applied
honestly: they act entirely inside one tree and cannot run anywhere else, so shipping them
globally would load them in every session that will never use them.

Seven shipped skills *refer* to a website skill by name. That is the correct cross-plugin
form — the caller names the skill, and the skill resolves its own paths when it runs. See
`3-script-references` (in RepoGuards).

---

## Decision 6: a site builds, the hub writes

[Decision 6](../decisions/6-content-flow.md) narrows what a site's own skills do. The
factory's side ships (`page-copy`, `translate-copy`, `privacy-scan`); each site adopts it
with a script of its own that copies from the hub and a check before it deploys:

- **A site's skills build and ship.** Everything said about an app — its card, its page,
  the page's translations, its privacy page, its prices, its media — is copied from the
  hub by a script, and the output is committed and never edited by hand.
- **What stays the site's own:** the studio's home page, navigation and footer, legal
  pages about the business, and pages whose source is another repo's README.
- **The copy happens before the commit.** The host that builds the site has no hub.
- **A check before deploy** fails when a string about an app differs from its source, or
  when the hub moved and the site was not derived again. It is switched on one app at a
  time, after that app's existing page has been imported into the hub.

---

## The version beside a download link

Optional. A site that shows the version of each download offers one npm script, `versions`:

| Command | What it does |
|---|---|
| `npm run versions -- --check` | compares the versions on the site with what is live, prints each one that differs, changes nothing, and exits 1 when the site is behind |
| the site's own publish command | refreshes the numbers before it publishes |

The number is read from the store's public page or the app's update feed, never typed and
never kept in the hub: it changes with every release, also when no text does. The skills
that upload a version run the check once that version is live, and ask before anything is
published. With no `$SITE`, or no such script, they say so and stop there.

---

## The one check worth running

```bash
python3 factory/check_urls.py --slug <app>
```

It reads the marketing, support and privacy URLs from the hub's `DATA.md`, substitutes the
app slug, and asks whether each one resolves. **It is not part of `deploy.py`** — it is the
only thing here that touches the network, and a check that fails when you are offline is a
check people learn to skip. Run it before a submission.

It answers "is something there". It does not read the page: a 200 on an empty privacy
policy passes here and fails review.
