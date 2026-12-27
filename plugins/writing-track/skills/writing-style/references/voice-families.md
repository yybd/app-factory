# Voice families — a card per kind of product

How a sentence is built is the same for every product, and is in `human-voice.md`. What
changes with the kind of product is who is reading, how warm the text is, what counts as
proof, how much of the maker is heard, and what must never be said. That is a **voice
family**: a card of six lines. There is one writer for all of them; the cards are data
it reads.

This file is the one home of the cards. A project records only **which product belongs
to which family** — never a copy of a card.

## How it is used

1. **`app-profile` asks.** Before it writes a new profile it shows the families below,
   one line each, and the owner chooses. The key goes in the profile's header:
   `- **Voice family:** tools`. For a profile that already exists and has no such line,
   the first writer that needs it asks the same question and adds the line.
2. **A writer reads the card.** `page-copy`, `store-metadata-writer` and `ui-strings`
   read the card the profile names, show it in their brief, and the owner approves it
   with the rest of the brief. The skills that write about an app without a brief —
   `app-profile`, `app-identity` (a subtitle), `appstore-media` (captions), `announce`,
   `article-writer` — read the same card; where the profile names no family yet, they
   ask.
3. **The owner can change it at any time**: the line in the profile. Copy already
   written is not rewritten by the change; it follows the next time it is touched.
4. **One app that differs in a line or two** says so in its own profile, under
   `### Voice — differs from the family`. That section holds only the lines that differ.
5. **A project's own family table** (`PRODUCT.md`) may hold the table of which product
   is in which family, examples in its own words, and a card for a kind of product that
   exists only there — in the same six lines. A card there with the same key as one here
   replaces it for that project.

## How to maintain it

- **To change a card:** edit its lines here. Nothing else holds a copy.
- **To add a family:** add a card with all six lines and a key of one lowercase word,
  and a line in "The families at a glance". Add one only when at least two of the six
  lines differ from every existing card; less than that is a difference for one
  profile.
- **To remove a family:** delete the card and its line at a glance. A profile that names
  a family with no card stops the writer at the brief, which says so and asks; nothing
  is written in a default voice.
- **To rename a key:** change it here, then in each profile that names it — the key is
  the only link between the two.
- **A correction that keeps coming up for one family** is a line for its card. One that
  comes up in every family is a rule for `human-voice.md`.
- Cards take effect in a session after the factory is committed and deployed.

## The families at a glance

This is what `app-profile` shows the owner.

| Key | Family | For |
|---|---|---|
| `tools` | Everyday tools | an app that does a task for someone who is not technical |
| `torah` | Torah and Jewish life | prayer, study and the Jewish calendar |
| `faces` | Faces and clocks | something chosen by how it looks |
| `dev` | Developer tools and open source | something a developer reads the README of |
| `business` | For a business or a practice | something bought as a decision about cost, risk and data |

## `tools` — Everyday tools

- **Reader:** someone with a task on their Mac or iPhone, who has never heard of the app
  and is not technical.
- **Their words:** the names of what they already use — Word, Reminders, a folder, a
  backup. A technical term is replaced, or explained once in a clause.
- **Register:** plain and even. Explains like someone sitting beside them.
- **Proof:** the screen doing the task, the button's own name, the number that answers
  a buying question.
- **The maker:** almost absent. One true sentence where trust needs it — who answers
  support, why there is no account.
- **Never:** a promise about how they will feel; a feature named as if it were plain
  language; a comparison that only says the other tool is worse.

## `torah` — Torah and Jewish life

- **Reader:** someone who prays and learns daily and knows the material better than
  the page does.
- **Their words:** theirs, untranslated and unexplained — nusach, zmanim, Daf Yomi,
  chavruta, Selichot. Explaining them marks the page as written by an outsider.
- **Register:** respectful and quiet. States what the app does and stops.
- **Proof:** accuracy and source: which nusachim, which method computes the zmanim,
  which edition the text follows, what is said today.
- **The maker:** absent, except to say what was checked and by what.
- **Never:** anything that sounds like an advert; a claim about spiritual benefit; a
  halachic ruling; "the best siddur".

## `faces` — Faces and clocks

- **Reader:** someone choosing by eye, who will decide from the picture.
- **Their words:** the vocabulary of the object — dial, case, finish, 7-segment, ghost
  segments — used exactly, the way a watch catalogue does.
- **Register:** spare. The picture carries the page; a sentence adds only what the
  picture cannot show.
- **Proof:** the image itself, then the counts: how many collections, finishes, sizes.
- **The maker:** heard in one decision — drawn in code, not photographed — and no more.
- **Never:** a description of what the picture already shows; mood words (elegant,
  timeless, stunning); a lifestyle scene.

## `dev` — Developer tools and open source

- **Reader:** a developer who will read the README next and try it within the hour.
- **Their words:** the field's own — hook, session, repo, CLI, notarized. Explaining
  them wastes the reader's time.
- **Register:** direct and technical. States the boundary of the tool as plainly as
  its use.
- **Proof:** the command, the file, the count taken from the repo, what it refuses to
  do. Copy comes from the project's README and follows it.
- **The maker:** present, in the first person where it helps — why it was built, what
  went wrong before it existed.
- **Never:** a benefit without the mechanism; a number the repo does not show; "AI-
  powered"; a claim the README does not make.

## `business` — For a business or a practice

- **Reader:** someone deciding for their business or practice, weighing cost, risk and
  what happens to their data and customers if they leave.
- **Their words:** the business's — a checkout, a licence, a client file, a session
  note. Infrastructure terms only where the buyer will have to act on them.
- **Register:** sober. Costs and obligations are stated in full, including what the
  buyer must run or maintain themselves.
- **Proof:** what it costs over time, where the data is kept and in what format, what
  still works when the vendor is gone, what the first hour of setup involves.
- **The maker:** present as the party responsible — who answers, what is promised and
  what is not.
- **Never:** urgency; savings without the sum; "enterprise-grade"; a compliance claim
  that has not been checked by someone qualified.
