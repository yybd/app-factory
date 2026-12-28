# Outside the site — being a known thing

On-page work raises the ceiling; only this raises the floor. A fully indexed site that
nothing on the open web points at can sit at zero impressions for a year, and nothing
technical explains it.

Everything here is **drafted by a skill and done by the owner**. Posting, submitting,
emailing or creating an account in someone's name is theirs; a draft is the skill's half.
`announce` (announce-track) writes the channel posts, and — in its reply mode — finds the
open threads that already ask about the problem and drafts answers to them, with each
venue's rules.

## The one-time entity pass

Make it trivial for a machine to conclude that one name, one domain, one set of profiles
and one set of products are the same thing.

- **One name, written identically everywhere** — site, store developer name, code-host
  organisation, professional and video profiles. Same one-line description, same logo.
  It is the precondition for a mention being attributed at all.
- **`Organization` and `Person` structured data on the home page with `sameAs`** to every
  real profile; each product page's markup names that organisation as publisher; each
  article names the person as author. Cheap and unambiguous — not an AI-visibility lever.
- **Every profile the owner controls links home**: the code repository's website field
  and README, the store listing's marketing, support and privacy URLs, package-registry
  metadata. These are the only reliably free links. (README links are usually
  `nofollow`; the value is association, referral and being read by coding agents.)
- **For an app:** the listing and the page agree — same name, same one-line description,
  same screenshots — and link to each other. A Smart App Banner and universal or app
  links are the strongest machine-readable statement that the domain and the app belong
  together; neither is a ranking signal.
- **A knowledge panel is a lagging indicator, not a task.** A Wikidata item is worth
  creating only once two or three independent, non-self-published references exist — and
  for a project before the organisation. Wikipedia is not realistic for a small studio,
  and trying early leaves a deletion record.

## The playbook — by expected return per hour

The ordering is judgment built on the evidence, not a measured ranking. Re-order rungs
5–9 each quarter by what the prompt panel shows is actually being cited in this site's
category.

| # | action | why | how to measure |
|---|---|---|---|
| 1 | **For an app: rewrite the store listing's long description as a citable page** — first paragraph says what it does, for whom, on which platforms, at what price model; names exact | store listings were the largest cited source for app recommendations in the one study there is | is the store page cited on the panel, and is the quoted sentence yours? |
| 2 | **The entity pass** above | prerequisite for everything below | a search for the brand shows the site and its profiles on page one |
| 3 | **Measurement before anything else changes** — both webmaster tools, the AI reports, the brand pattern, the prompt panel; record the baseline | otherwise nothing below can be attributed | it is the measurement |
| 4 | **Every repository points home** — README first line with the name, a link to the project page and to the article that explains it | read by coding agents and by people | referrals from the code host; coding prompts on the panel |
| 5 | **One demo video per product**, on a channel under the brand name: the name spoken, a question-style title, the answer in the description, corrected captions; embedded on the page | mentions on video are the strongest measured correlate, on established brands | is the video cited in Google's AI surfaces? |
| 6 | **One reference asset a quarter** — a complete, maintained, non-promotional answer to a question the buyers already search | the only link the site earns by writing | impressions and referring domains for that URL; Bing's cited pages |
| 7 | **Release-driven community posts** — one per genuinely new thing, in the venues that allow it, authorship disclosed, the author present to answer | third-party mentions | referrals on the day; new referring domains in four to eight weeks |
| 8 | **Cross-post each article** after the original is indexed, with a link to the original at the top | those hosts are among the most cited domains | the original stays the indexed version for its title query |
| 9 | **Get into other people's lists and comparisons** — find the three third-party pages AI answers already cite for the category (the panel records them) and send the author a short factual note | position in *third-party* lists tracks recommendation | included or not; recommended on those prompts or not |
| 10 | **Access for small reviewers**; a podcast or guest piece when invited or when there is a real story | mentions | mentions found, referrals |

## Never

1. Buy links, sponsored placements, list inclusions or directory-submission packages.
2. Offer a licence, a code, a discount or money **in exchange for** a link, a review or a
   mention.
3. Write, buy, solicit from friends, or generate any review or testimonial; gate a
   review prompt to happy users only.
4. Post about the product on any forum without disclosing authorship; use a second
   account; ask anyone to upvote; automate submissions.
5. Publish a "best X" list on the site that ranks the site's own product first.
6. Use keyword-rich anchors in links the owner controls on other sites — the brand name
   or the bare URL only. Across the owner's own sites: visible, few, where a reader
   would want them.
7. Join a link exchange, or build sites whose purpose is linking.
8. Create an encyclopedia or knowledge-base entry about yourself without independent
   sources, or edit one without disclosing the conflict of interest.
9. Add rating or review markup that is not backed by real, visible, attributable ratings.
10. Cross-post a full article before the original is indexed.
11. Report a vendor tracker's AI-visibility number as fact, or build the plan on one
    third-party platform.

## Keeping the board

The state directory holds `offsite.md`: one row per listing, profile, post or outreach —
*not started · drafted · published (date, URL) · declined*. A site that already keeps
such a board elsewhere names it in the descriptor (`offsite_board`) and this skill reads
and updates that one instead of starting a second.
