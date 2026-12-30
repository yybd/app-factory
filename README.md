*English · [עברית](README.he.md)*

<img src="docs/media/logo.svg" width="96" alt="App Factory logo">

# App Factory

**58 skills that build, describe, ship and announce apps** — to the App Store and
Google Play, and outside them, on the Mac, on Windows and on Linux. Each one loads only where it is wanted.

*The story behind it — why one big instructions file stopped holding, and what replaced it:
[the article](https://www.bdtech.app/blog/skills-and-tracks?utm_source=github).*

![Three of the skills' scripts, run for real: enable.py picks the tracks, check_name.py audits a name against the live App Store, measure_copy.py catches a translation that dropped a claim](docs/media/app-factory-demo.gif)

They are Claude Code plugins. You enable the tracks a repo needs, and a session opened
there carries them; a session opened anywhere else does not.

> **Built for Claude Code, and tested only there.** The scripts the skills run are
> ordinary command-line tools any agent can call, but the loading — tracks, the
> marketplace, `enable.py` — is Claude Code's plugin system, and most skills find their
> scripts through `${CLAUDE_PLUGIN_ROOT}`, which only Claude Code sets.

```bash
claude plugin marketplace add yybd/app-factory
cd ~/code/my-app && python3 ~/.claude/plugins/marketplaces/app-factory/factory/enable.py
# then the install lines it prints, and QUICKSTART for the rest
```

**[QUICKSTART.md](QUICKSTART.md)** walks the whole thing — fifteen minutes, one app,
with a check after every step.

---

## The problem it is built around

The usual way to steer a coding agent is one large instruction file. Everything goes in:
release rules, test conventions, SEO, the way you name things. It does not hold. The
file grows past what stays in view, rules contradict each other, and the agent proposes
an Android deploy while you are editing a website.

The failure is not that the agent forgets. It is that **everything was told to it at
once, whether or not it applied**.

So: nothing is global. A skill is a document the agent loads *when its description
matches what you asked for*, and the descriptions are the only part that is always in
context. What it costs to have 58 of them available is about 12,400 tokens of
descriptions — and only in a repo where you turned them on.

## The shape

Ten tracks of skills, plus one that does setup:

| Track | Skills | |
|---|---|---|
| `apple-track` | 17 | the App Store, the Mac App Store, and direct distribution outside both |
| `android-track` | 10 | Google Play, and getting a build onto a device |
| `shared-track` | 7 | the work that is the same either way: naming, the profile, release order, prices, privacy |
| `writing-track` | 6 | everything a customer reads: the craft, the page's words, translation, review, and the order they are written in |
| `web-track` | 7 | a site's structure, an audit of it, whether search finds it, and what to write so it does |
| `capacitor-track` | 2 | web-in-a-shell apps, where the bugs live in the seam |
| `design-track` | 1 | visual craft for any HTML interface |
| `windows-track` | 4 | a Windows installer that updates itself, built and tested on a Mac without CI |
| `linux-track` | 2 | a deb and an AppImage, built and checked on a Mac in a VM, published from your own server |
| `announce-track` | 1 | the posts that announce a release or an article, checked per channel, posted only on a yes per post |
| `factory-setup` | 1 | on everywhere; says when a repo looks like an app and no track is on |

Each track's own README lists what is in it, what it costs, and what it needs installed.
*The counts above are generated from the skills on disk — in this repo, every number
that can be counted is.*

## Two kinds of skill

**Executors** do one thing: `play-store-ship` builds, signs and uploads an AAB.
`apple-icon-generator` writes every icon size from one image.

**Orchestrators** sequence executors without doing their work. `release-app` reads
where each route stands — a store, a direct download, the site — then drives identity,
compliance, media, copy, the version bump, the build and the upload for the routes that
need them, and hands the website leg off explicitly rather than doing it silently.

The division matters because the second kind is where a release goes wrong: not in any
single step, but in the order, and in the step nobody remembered.

## The path of one app

By role, in the order the work is done. Each role hands the next one a file, never a
conversation; an orchestrator holds the order and stops for the owner before anything
leaves the machine.

```
orchestrator        reads what is live, shows what will run, runs only that
     │
1  identity         the name and the feature list            ──►  README
2  profile          what it does, for whom, against what     ──►  the profile
3  writers          in the app · the page · each store       ──►  one text per surface
4  translator       the meaning, once, for every surface     ──►  the other languages
5  reviewer         facts against the code, and a cold read  ──►  the content log
6  privacy          what the code collects and sends         ──►  the policy
7  media            screenshots and previews, from a build   ──►  each store's set
8  build and ship   sign, upload, submit                     ──►  the stores
9  the site         a page built from the same words         ──►  a live page
10 after            reviews, prices, keywords, search        ──►  the next round
```

| Role | Skills | Takes | Hands over |
|---|---|---|---|
| Orchestrator | `release-app` (every route, first or update), `content-flow` (the words alone) | the code, what is live, the state file | a table of where each route stands, the order, and a stop before each submission |
| Identity | `app-identity` | the code | the name, subtitle and feature list in the README |
| Profile | `app-profile` | the README, the code, the owner's answers | one profile every later text quotes |
| Style, under every writer | `writing-style` | the voice family in the profile, and a draft | how a name, a screen, a listing, a page or a reply is worded: read before writing, run after |
| Writers | `ui-strings`, `page-copy`, `store-metadata-writer` | the profile and a brief the owner approves | the app's strings, the page file, each store's fields |
| Translator | `translate-copy`, with the platform's localization skill | a text and its glossary | the same meaning in each language |
| Reviewer | `copy-review` per text, `copy-audit` across surfaces | a finished text | findings in the content log; it rewrites nothing |
| Privacy | `privacy-scan` | the code | what is collected, for the policy and the store labels |
| Media | `appstore-media`, `play-store-media`, `microsoft-store-media` | a build | screenshots and previews per store and language |
| Build and ship | `ship-apple-app`, `play-store-ship`, `microsoft-store-ship`, and the deliver skills | the listing and a signed build | a submission, after the owner's yes |
| Outside the stores | `macos-direct-distribution` with `notarize-and-distribute`, `windows-direct-distribution`, `linux-local-build` with `linux-direct-distribution` | a build | a download from your own server that updates itself, or says a newer version exists |
| The site | `page-builder`, `web-seo` (the gate before a publish), and the site's own build skill | the page file | a live page that says what the store says, and that search can find |
| After | `app-store-reviews-responder`, `play-store-reviews-responder`, `price-sync`, `aso-keywords`, `seo-measure`, `content-planner`, `announce` | what is live | replies, one price everywhere, the reading against its target, the next thing to write |

This is the main line, not the whole list: **[SKILLS.md](SKILLS.md)** has every skill,
**[ORCHESTRATION.md](ORCHESTRATION.md)** has who calls whom and where a review happens,
and **[APP-LIFECYCLE.md](APP-LIFECYCLE.md)** has what each step needs.

## What it will do to your repos

It writes files in the repo you point it at, reads credentials in place without ever
copying or printing them, and uploads to the stores at the end of skills whose whole job
that is. It never submits an app for review, never changes a price, and never pushes.

There is one directory it will delete from. **[TRUST.md](TRUST.md)** is the full list,
written to be read before you enable anything.

## What you need

Nothing, to install. Individual skills need what they need — Xcode for Apple, a JDK for
Android, `fastlane` for either store — and each says so and stops rather than failing
halfway. **[COMPATIBILITY.md](COMPATIBILITY.md)** has the table.

You do **not** need a data repo, a website, or the companion guards project. All three
are optional and the skills detect their absence rather than assuming it.

## Further

| | |
|---|---|
| [QUICKSTART.md](QUICKSTART.md) | install to first working skill |
| [TRUST.md](TRUST.md) | what the skills do to your repos and stores |
| [COMPATIBILITY.md](COMPATIBILITY.md) | platforms, tools, credentials, versions |
| [SKILLS.md](SKILLS.md) | every skill and where it loads |
| [APP-LIFECYCLE.md](APP-LIFECYCLE.md) | the whole path from finished code to a live listing |
| [ORCHESTRATION.md](ORCHESTRATION.md) | the skills that drive other skills, the order they run them in, and where a review happens |
| [HOW-IT-WORKS.md](HOW-IT-WORKS.md) | loading, the plugin cache, and the three traps |
| [CONTRIBUTING.md](CONTRIBUTING.md) | adding a skill, and the rules that came from real failures |
| [FAQ.md](FAQ.md) | the glossary, and the questions installing raised |
| [CHANGELOG.md](CHANGELOG.md) | what changed, and why a version matters |
| [UPGRADING.md](UPGRADING.md) | what stops working when you move to a newer version, and what to do |
| [SECURITY.md](SECURITY.md) | what is handled, and how to report something |
| [docs/](docs/README.md) | a page per skill, the contracts a hub and a site must meet, the decisions and why, and how the copy system is kept right ([maintenance/2](docs/maintenance/2-copy-system.md)) |

## Working across several repos

Once you are shipping more than one app, a second problem appears: an app's code, its
listing text and its website are different repos, and a session stands in exactly one of
them. Work left in another is not missing — it is invisible, which is how "done" gets
said over a clean `git status`.

That is [RepoGuards](https://github.com/yybd/repo-guards): one registry that decides
which tracks load where, and guards that refuse a write into a repo the session is not
standing in. It is a separate marketplace, it is optional, and nothing here requires it.

---

**Licence:** MIT, except two skills that came from elsewhere and keep their own —
see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
