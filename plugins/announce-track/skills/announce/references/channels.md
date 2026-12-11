# Channels — what each is for, and the rules that bite

Two kinds of rule below. **Mechanical** ones the checker enforces: break them and the
channel cuts, mangles or ignores the post. **Conventions** are judgment — widely held,
not documented by the channel, and said as such.

## Hacker News — Show HN

- **For:** a thing people can try now. Link the thing (the repo, the page), not an
  article about it.
- **Mechanical:** title ≤ 80 characters, starting `Show HN: `. When a URL is submitted
  the text field stays empty. Comments are plain text: backticks, `>`, `#` and `**` show
  as typed — write paragraphs separated by a blank line.
- **Convention:** the author posts the first comment at once — what it is, why it exists,
  its known limits, a link to the write-up. Be there for hours and answer everything.
  Most Show HN posts stay on /newest; that is the normal outcome, not a failure. Never
  ask for votes.
- **Convention, the first comment's shape:** what it is, end to end, in the first
  sentence; then why it exists, how it works, where it stops. No cost or investment line
  — here it reads as marketing. Close by asking where it gets in the way, and that pull
  requests improving it are welcome.
- **Voice:** plain, technical, modest. No adjectives about the work, no "big
  investment", no call to action beyond *"I'd like to hear where it gets in your way"*.
  Known limits stated up front, not discovered in the replies.

## Reddit

- **For:** a community that already has the problem (a tool's own subreddit, a platform's).
- **Mechanical:** title ≤ 300 characters.
- **Convention:** read the subreddit's rules first — many forbid self-promotion outright.
  Lead with the lesson or the problem, not the product. New accounts with no karma are
  filtered in most communities.
- **Convention, by kind of subreddit:** a general one (r/ClaudeAI) takes the pain, then
  the end-to-end line, and may say what it cost to build and that it is open source. A
  technical one (r/ClaudeCode and the like) takes lessons, not a pitch — no cost line.
  Both end inviting the reader to try it, fork it, improve it.
- **Voice:** a member of the community telling what they learned — the lesson or the
  problem first, the product after. Follow the subreddit's showcase rule where it has one
  (r/ClaudeAI: what was built, how Claude or Claude Code helped, what was learned, that it
  is free to try). Minimal promotion.

## LinkedIn

- **For:** people who know the author. Write in their language.
- **Mechanical:** no Markdown — `**`, backticks, `#` headings and `[text](url)` show as
  typed. Plain paragraphs; a bare URL becomes a link.
- **Mechanical, in a right-to-left UI:** when the LinkedIn interface is in Hebrew (or
  another RTL language), an @mention at the **start** of an English comment or reply is
  wrapped in U+200F (right-to-left) marks, and the whole comment flips right-to-left.
  Put the mention at the end, or leave it out, and check the rendered comment.
- **Convention:** the link goes in the first comment rather than the post body — posts
  with external links are commonly believed to be shown less. A belief, not a documented
  rule; say so if asked.
- **Convention, the post's shape:** the pain in concrete steps in the opening lines (all
  the feed shows before *see more*), then what it is end to end, then the investment and
  the open-source release in the owner's words, the details, the why, and a closing
  invitation — try it, fork the repo, improve it — before "Link in the first comment".
- **Voice:** professional but personal — what I built and why, in full sentences. No
  hashtag walls: five at most, at the end.

## X and Bluesky

- **For:** an existing following. A new account with no followers reaches almost no one;
  replies in existing conversations reach more than posts.
- **Mechanical:** X — 280 characters per post, every URL counted as 23, and **weighted**:
  Latin, Hebrew and most scripts, spaces, dashes and quotes count 1; anything else counts
  2 — `•`, `…`, `→`, CJK, and every emoji however it is built. A bulleted list can pass a
  plain count and still be refused; the checker counts the way X does. Bluesky — 300.
- A thread: the problem, what did not work, what does, the link last. The first post
  carries the pain and the end-to-end line (and, for something given away, the
  investment and that it is open source); the last carries the invitation to try, fork
  and improve, with the link.
- **Voice (X):** conversational, a little informal, a hook in the first line —
  *"Shipping an app is weird. You finish the code and you're halfway there."* Fragments
  are fine ("Signing. Compliance. Store copy."). Bullets are fine, but `•` counts 2. One
  link, in the last post.

## dev.to and Medium — cross-posts

- **For:** a second audience for an article that already lives at its canonical URL.
- **Mechanical (dev.to):** front matter must be the first thing in the file;
  `canonical_url` names the original; `published: false` keeps it a draft; at most 4 tags.
- **Medium:** prefer *Import a story* with the canonical URL — Medium sets the canonical
  link itself. Pasted by hand, set *Customize canonical link* in the story's settings.
- **Both:** absolute links only. Add an "Originally published at" line.
- **Voice:** the article's own. A cross-post is a copy of the canonical, never
  rewritten for the channel.
- **When:** after the launch channel, not before — the launch is where it should be seen
  first.

## Replies in existing threads

For the skill's reply mode. Each row is dated: rules move, and a row older than a few
months is read again before it is relied on. **Verified** — read on the venue's own rules
page or met at submit on that date; **reported** — from search snippets, a third party,
or a page that refused automated reading.

**Everywhere:** the reply is complete without the product; affiliation is disclosed in
the reply itself; no second accounts, no vote requests; a link refused is a product named
without a URL, never an obfuscated link.

| venue | the rules that bite | status |
|---|---|---|
| **Stack Exchange** (Ask Different and the rest) | Affiliation must be disclosed in the post. If most of an account's answers mention the same product, it is spam even when disclosed — space them, and let some name no product. Links are `nofollow`. The post form shows a CAPTCHA for new accounts: the owner ticks it. | disclosure: reported 2026-12-11 (`/help/promotion` refused automated reading; read on a mirror); CAPTCHA: verified 2026-12-11, at submit |
| **Ask Different** in particular | Content drafted with a generative AI tool must say so, name the tool, and the poster must have verified it is correct (meta.apple.stackexchange.com, question 4356). | verified 2026-12-11 |
| **UniFi community** (community.ui.com) | External links are refused at submit ("External links are not allowed"): name the product without a URL. A how-to goes in as post type *Discussion*. The old rsync threads are locked, so a how-to is a new post that names them. No guidelines page (404). | verified 2026-12-11, at submit |
| **TrueNAS forum** (forums.truenas.com, Discourse) | AI help is allowed, but the poster is responsible and must verify; code posted says how it was tested and whether AI helped. New accounts cannot post links ("you can't include links in your posts"). New posts are held for moderator approval — record *pending approval*. | verified 2026-12-11 (guidelines page; link refusal and hold met at submit) |
| **QNAP community** (community.qnap.com, Discourse) | Standard Discourse "don't post spam". A new account's first post is held for staff review; once approved the account is released and links are allowed (rendered `rel="nofollow ugc"`). | verified 2026-12-11 |
| **AlternativeTo** — a listing, not a reply | No links inside the description; English only; no vote incentives. The free review queue is very slow; after submit it offers paid priority ($15 / $29) — the owner's decision, never bought for them. | verified 2026-12-11 (FAQ, and the offer after submit) |
| **awesome-mac** (GitHub PR) — a listing, not a reply | One PR per item, alphabetical, title case, one sentence; keep `README.md` and the `-zh`, `-ja`, `-ko` READMEs in step. Say in the PR that you make the app. | verified 2026-12-11 (the repo's CONTRIBUTING guide) |
| **Reddit** | Refuses automated reading; each subreddit's rules are read by hand at `/r/<sub>/about/rules`. Many forbid self-promotion or confine new projects to a megathread. | reported 2026-12-11 |
| **TidBITS Talk** (talk.tidbits.com, Discourse) | Standard Discourse guidelines ("don't post spam"), no AI clause. **No public sign-up:** Log In goes to a tidbits.com account (no register link; the WordPress register page is a 404), and the only "Join" link is the paid membership page. Check that the owner has an account before drafting for it. | verified 2026-12-11 |
| **V2EX** | Bans AI-generated content. | reported 2026-12-11 |
| **Zenn, Qiita** | Technical articles are welcome; the product is named at the end only, not as the subject. | reported 2026-12-11 |

A venue met for the first time gets a row here with its date and status, in the same
change as the campaign that met it.

## Posting by browser

For step 6 of the skill, when the user asked Claude to post. Practical, learned by doing:

- **File inputs.** The image button on most composers creates its `<input type="file">`
  on click and opens the operating system's file picker, which the browser tools cannot
  drive. Do not click it: find the input (or expose the one the button creates) and use
  the browser tool's file-upload action on it. Then confirm the preview appeared.
- **Line breaks.** Type paragraphs with the channel's own line-break key — in comment
  boxes Enter often submits, and shift+Enter is the line break. After typing, count the
  paragraphs in the composer against the draft before asking for the yes.
- **What you see is the check.** Read the rendered post or comment after it is live, not
  the composer: direction, paragraphs, the link and the image are only certain there.
- **Login pages are a stop.** A sign-in form, a consent banner or a "create account"
  step is the user's to handle; ask them and wait.
