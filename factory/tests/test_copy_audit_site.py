"""copy-audit's website check — the site's copy against the hub.

    python3 factory/tests/test_copy_audit_site.py

What is pinned here: that an app is tied to a place on the site only by evidence (its
marketing URL through the hub's domain map, a card's link, a suite page's `<prefix>_url`,
a folder named after the slug); that an app with a `site/page.md` is compared with that
file — its card sentence, hero claim and meta description, and `site/page.<lang>.md` for
another language — and never with its profile: a card which drifted from the card
sentence is reported with both wordings, in English and in Hebrew, and one that matches
is not; that an app which is on the site and has no `site/page.md` gets one finding
telling the owner to run `content-flow`, and its wording is compared with nothing; that a
price outside prices.json, an old name and a withdrawn app still shown are
reported; that a page shared by two apps is judged against both; that a key one language
lacks and a number that differs between languages are reported; and that without a site
the check is skipped and says so. Every hub and site here is a temporary fixture.
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(REPO, "plugins", "writing-track", "skills", "copy-audit", "scripts", "audit_copy.py")

OLD_CARD = "A weekly question: vetted contributors write the answers, in one long chat."
NEW_CARD = "A weekly question on the parasha. Approved writers post the answers."
HE_OLD = "שאלה שבועית: מורשים מסוננים כותבים את התשובות."
HE_NEW = "שאלה שבועית על הפרשה. כותבים מאושרים מפרסמים תירוצים."


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def profile(card, extra="", head=""):
    return (f"# x — Product Profile\n{head}\n- **Marketing URL:** {extra}\n\n"
            f"## Derived copy (house voice)\n- **One-liner (≤10 words):** Questions and answers.\n"
            f"- **Catalog-card sentence (the `app.<slug>.desc`):** {card}\n"
            f"  *(Revised.)*\n- **Short description (≤160 chars, meta/OG):** A weekly question "
            f"with answers from approved writers.\n\n## Media\n")


PAGE_CARD = "A Hebrew calendar with the day's prayer times."
STALE_PROFILE_CARD = "An old card sentence nobody uses."
PAGE_HE_HERO = "התאריך העברי וזמני היום, במסך אחד."


def page(card, hero, desc, lang="en", note=""):
    return (f"---\ngenerated_by: page-copy\nlang: {lang}\n---\n\n# x\n\n## What it is\n\n"
            f"A calendar.\n\n- **Hero claim:** {hero}\n- **Card sentence:** {card}{note}\n\n"
            f"## Features\n\n- **Shows:** `media/a.png` — the month\n\n"
            f"## Meta\n\n- **Title:** x\n- **Description:** {desc}\n")


def fixture(root):
    hub, site = os.path.join(root, "hub"), os.path.join(root, "site")
    write(os.path.join(hub, "2-marketing", "README.md"),
          "| domain | repo folder | project |\n|---|---|---|\n"
          "| www.studio.test | *(repo root)* | main |\n"
          "| torah.studio.test | `sites/torah` | p1 |\n"
          "| tabs.test | `sites/tabs` | p2 |\n")
    write(os.path.join(hub, "prices.json"),
          '{"apps": {"wordtabs": {"name": "Tabs", "store": "39.99", "direct": "39.90", "asc_app_id": "6770962573"},'
          ' "exceltabs": {"name": "Tabs Excel", "store": "19.99", "direct": "19.90"}}}')
    # chiluka: drifted card (catalog + suite, en + he), page found by slug folder
    write(os.path.join(hub, "chiluka", "profile.md"), profile(STALE_PROFILE_CARD, "https://chiluka.studio.test"))
    write(os.path.join(hub, "chiluka", "site", "page.md"),
          page(NEW_CARD, "Questions and answers.", "A weekly question with answers from approved writers.",
               note="\n  *(Revised.)*"))
    write(os.path.join(hub, "chiluka", "site", "page.he.md"),
          page(HE_NEW, "שאלות ותשובות.", "שאלה שבועית עם תשובות מכותבים מאושרים.", lang="he"))
    # keilla: on the site with no site/page.md; marketing URL resolves through the domain
    # map; renamed once
    write(os.path.join(hub, "my-keilla", "profile.md"),
          profile("A free network for shuls.", "https://torah.studio.test/keilla",
                  head="- **Name:** MyKehilla (was KehillaBoard)"))
    # the two tab apps share one site; exceltabs is withdrawn
    write(os.path.join(hub, "wordtabs", "profile.md"), profile("Tabs for Word.", "https://tabs.test"))
    write(os.path.join(hub, "exceltabs", "profile.md"),
          profile("Tabs for Excel.", "https://tabs.test", head="> **REMOVED FROM SALE — 2026-09-18.**"))

    # luach: its profile carries card and description sentences of its own, which must
    # not be read; the hero claim runs over two lines, as the template's does.
    write(os.path.join(hub, "luach", "profile.md"), profile(STALE_PROFILE_CARD))
    write(os.path.join(hub, "luach", "site", "page.md"),
          page(PAGE_CARD, "The Hebrew date and the day's prayer times,\n  on one screen.",
               "A Hebrew calendar with prayer times for any city."))
    write(os.path.join(hub, "luach", "site", "page.he.md"),
          page("לוח עברי עם זמני היום.", PAGE_HE_HERO, "לוח עברי עם זמני היום לכל עיר.", lang="he"))

    write(os.path.join(site, "README.md"), "# site\n")
    write(os.path.join(site, "content", "en.json"),
          '{"app.chiluka.desc": "%s", "app.tabs.desc": "Tabs for Word and Excel.",'
          ' "app.luach.desc": "A Jewish calendar with times."}' % OLD_CARD)
    write(os.path.join(site, "apps", "luach", "i18n", "en.json"),
          '{"meta_desc": "A Hebrew calendar with zmanim for your city and holidays.",'
          ' "hero": "The Hebrew date and the day\'s prayer times, on one screen."}')
    write(os.path.join(site, "apps", "luach", "i18n", "he.json"),
          '{"meta_desc": "לוח עברי עם זמני היום לכל עיר.", "hero": "התאריך העברי וזמני התפילה של היום."}')
    write(os.path.join(site, "apps", "index.html"),
          '<h3>Luach</h3><p data-i18n="app.luach.desc">x</p>\n'
          '<h3><a href="https://chiluka.studio.test">Chiluka</a></h3><p data-i18n="app.chiluka.desc">x</p>\n'
          '<h3><a href="https://tabs.test">Tabs</a></h3><p data-i18n="app.tabs.desc">x</p>\n')
    write(os.path.join(site, "sites", "torah", "i18n", "en.json"),
          '{"chiluka_url": "{{__root}}chiluka/", "chiluka_card": "%s",'
          ' "keilla_url": "{{__root}}keilla/", "keilla_card": "A free network for shuls.",'
          ' "keilla_note": "Formerly KehillaBoard, in 3 languages."}' % OLD_CARD)
    write(os.path.join(site, "sites", "torah", "i18n", "he.json"),
          '{"chiluka_url": "{{__root}}chiluka/", "chiluka_card": "%s",'
          ' "keilla_url": "{{__root}}keilla/", "keilla_card": "רשת חינמית לבתי כנסת. עוד משפט."}' % HE_OLD)
    write(os.path.join(site, "sites", "torah", "chiluka", "i18n", "en.json"),
          '{"meta_desc": "A weekly question with answers from approved writers.", "hero": "Questions and answers."}')
    write(os.path.join(site, "sites", "torah", "keilla", "i18n", "en.json"), '{"meta_desc": "A free network."}')
    write(os.path.join(site, "sites", "tabs", "i18n", "en.json"),
          '{"buy": "Tabs for Office, $39.99, or $19.90 for Excel alone.", "bundle": "Both for $12.00.",'
          ' "count": "Works with 3 apps.", "only_en": "Hello."}')
    write(os.path.join(site, "sites", "tabs", "i18n", "he.json"),
          '{"buy": "‏Tabs for Office, ‏$39.99, או ‏$19.90 ל-Excel.", "bundle": "שניהם ב-‏$12.00.",'
          ' "count": "עובד עם 4 אפליקציות."}')
    return hub, site


def run(args, env_site=None):
    env = dict(os.environ)
    env.pop("SITE", None)
    env.pop("APP_HUB", None)
    if env_site:
        env["SITE"] = env_site
    r = subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def section(out, app):
    """The lines under one app's heading."""
    lines, inside = [], False
    for line in out.splitlines():
        if line.startswith("── "):
            inside = line.startswith(f"── {app} ")
            continue
        if inside:
            lines.append(line)
    return "\n".join(lines)


def main():
    fails = 0

    def check(ok, label, detail=""):
        nonlocal fails
        fails += 0 if ok else 1
        print(f"{'✓' if ok else '✗'} {label}" + (f"   [{detail[:600]}]" if detail and not ok else ""))

    with tempfile.TemporaryDirectory() as root:
        hub, site = fixture(root)
        code, out = run(["--hub", hub, "--site", site, "--map"])
        check(code == 0, "the audit runs over a hub and a site", out)

        ch = section(out, "chiluka")
        check("content/en.json app.chiluka.desc — card links to the marketing URL" in ch,
              "a catalog card is tied by its link to the marketing URL", ch)
        check("sites/torah/chiluka — page folder named after the slug" in ch,
              "a page folder named after the slug is tied, and says so", ch)
        check("chiluka_url → sites/torah/chiluka/" in ch, "a suite card is tied by its _url key", ch)
        check(f"site:    {OLD_CARD}" in ch and f"page:    {NEW_CARD}" in ch,
              "a drifted catalog card is shown beside the page file's sentence", ch)
        check("sites/torah/i18n/en.json chiluka_card" in ch, "the suite card's English drift is reported", ch)
        check("sites/torah/i18n/he.json chiluka_card" in ch and HE_NEW in ch,
              "the suite card's Hebrew drift is compared with site/page.he.md", ch)
        check('he.json chiluka_card ≠ site/page.he.md "Card sentence"' in ch,
              "and the finding names the Hebrew page file", ch)
        check("(Revised.)" not in ch, "a sentence's trailing note is not part of the sentence", ch)
        check("sites/torah/chiluka [en] meta_desc" not in ch and "sites/torah/chiluka [en] hero" not in ch,
              "a page that says what the page file says is not reported", ch)

        lu = section(out, "luach")
        check('content/en.json app.luach.desc ≠ site/page.md "Card sentence"' in lu
              and f"page:    {PAGE_CARD}" in lu,
              "an app with a site/page.md has its card compared with the page file", lu)
        check(STALE_PROFILE_CARD not in out and "≠ profile" not in out,
              "no app's profile is read for the site's wording", out)
        check('apps/luach [en] meta_desc ≠ site/page.md "Description"' in lu,
              "a meta description that drifted from the page file's Meta section is reported", lu)
        check("apps/luach [en] hero" not in lu,
              "a hero that matches the page file's hero claim, wrapped over two lines, is not reported", lu)
        check('apps/luach [he] hero ≠ site/page.he.md "Hero claim"' in lu and PAGE_HE_HERO in lu,
              "another language is compared with site/page.<lang>.md", lu)
        check("apps/luach [he] meta_desc" not in lu, "a translated string that matches is not reported", lu)

        kl = section(out, "my-keilla")
        check("has no site/page.md in the hub" in kl and "`content-flow`" in kl,
              "an app on the site with no site/page.md is told to run content-flow", kl)
        check("keilla_card ≠" not in kl and "meta_desc ≠" not in kl,
              "and its wording is compared with nothing", kl)
        check("has no site/page.md" not in ch and "has no site/page.md" not in lu,
              "an app that has its page file gets no such finding", ch + lu)
        check("sites/torah/keilla — marketing URL https://torah.studio.test/keilla" in kl,
              "a marketing URL resolves through the hub's domain map", kl)
        check('old name "KehillaBoard"' in kl, "an old name still on the site is reported", kl)

        ex = section(out, "exceltabs")
        check("sites/tabs — marketing URL https://tabs.test (shared with wordtabs)" in ex,
              "a page two apps share says it is shared", ex)
        check("withdrawn" not in ex, "a withdrawn app's shared page is not reported while a live app owns it", ex)
        check("has no site/page.md" not in ex, "a withdrawn app is not asked for a page file", ex)
        wt = section(out, "exceltabs")   # a shared page's facts are reported under its first owner
        check("$12.00" in wt and "price-sync" in wt, "a price in no prices.json entry is reported", wt)
        check("$19.90" not in wt and "$39.99" not in wt,
              "a price that belongs to an app sharing the page is accepted", wt)

        lang = section(out, "the site's languages")
        check("sites/tabs/i18n/he.json lacks 1 key(s) English has: only_en" in lang,
              "a key Hebrew lacks is reported", lang)
        check("sites/tabs/i18n count: numbers differ — en 3; he 4" in lang,
              "a number that differs between languages is reported", lang)
        check("keilla_card: en has 1 sentence(s), he 2" in lang,
              "a sentence Hebrew has and English lacks is reported", lang)
        check("sites/tabs/i18n buy" not in lang, "the same numbers in both languages are not reported", lang)

        # a withdrawn app that owns its place alone is reported
        write(os.path.join(site, "content", "en.json"),
              '{"app.chiluka.desc": "%s", "app.exceltabs.desc": "Tabs for Excel."}' % OLD_CARD)
        write(os.path.join(site, "apps", "index.html"),
              '<h3>Excel Tabs</h3><p data-i18n="app.exceltabs.desc">x</p>\n')
        code, out = run(["--hub", hub, "--site", site])
        ex = section(out, "exceltabs")
        check("content/en.json app.exceltabs.desc: the profile says this app is withdrawn" in ex,
              "a withdrawn app's own catalog card is reported", ex)

        code, out = run(["--hub", hub])
        check("The website was not checked: $SITE is not set" in out and "site-" not in out,
              "without a site the check is skipped, and the report says so", out)
        code, out = run(["--hub", hub], env_site=site)
        check("site-copy" in out, "$SITE is read when --site is not given", out)

    print(f"\n{'✗' if fails else '✓'} {fails} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
