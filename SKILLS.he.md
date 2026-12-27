*[English](SKILLS.md) · עברית*

# סקילים ומסלולים במפעל האפליקציות

הכלל שקובע היכן סקיל יושב הוא: **סקיל שנדרש תוך כדי עבודה על אפליקציה יושב במפעל (בתוך מסלול רלוונטי); סקיל שנדרש רק כשעומדים בתוך פרויקט מסוים יושב בתוכו.**

למידע נוסף על מנגנון הטעינה והפריסה, ראו את [HOW-IT-WORKS.he.md](HOW-IT-WORKS.he.md).

**לסקיל בודד** — מה הוא, מה נדרש לפני שהוא יכול לרוץ, ומה השלבים שלו — ראו את הדף שלו תחת [docs/skills/](docs/skills/README.md). הדפים האלה מחוללים מהסקילים עצמם (באנגלית); הקובץ הזה הוא המפה של איך הם משתלבים.

---

## החלוקה בפועל (Tracks)

הסקילים במפעל מקובצים ל"מסלולים" (Tracks). איזה repo מקבל איזה מסלול נקבע תחת ה-`tracks` ברישום של RepoGuards — `$REPO_GUARDS/tools/registry.json`.

**המעקות אינם כאן.** `RepoGuards` הוא marketplace נפרד, והוא **אופציונלי**. הוא מכריע איפה נטענים המסלולים מתוך רישום מרכזי אחד, וזו התשובה הנכונה ברגע שעובדים על כמה ריפואים. בלעדיו, `factory/enable.py` מדליק את המסלולים לפי ריפו.

| מסלול | כמות סקילים | לאיזה פרויקטים מיועד |
|---|---|---|
| `apple-track` | 17 | Repo של אפליקציה |
| `android-track` | 10 | Repo של אפליקציה |
| `shared-track` | 8 | Repo של אפליקציה **וגם** ההאב |
| `writing-track` | 6 | בכל מקום שנכתב בו טקסט ללקוח — Repo של אפליקציה, ההאב, האתר. נדרש לצד `apple-track`, `android-track`, `capacitor-track` ו-`windows-track` |
| `web-track` | 6 | האתר (Web) |
| `capacitor-track` | 2 | Repo של אפליקציה |
| `design-track` | 1 | אפליקציה והאתר כאחד |
| `windows-track` | 4 | Repo של אפליקציית דסקטופ שיוצאת לווינדוס |
| `announce-track` | 1 | כל ריפו שמכריזים ממנו — של אפליקציה, של כלי, של אתר |
| `factory-setup` | 1 | **בכל מקום** — ראו למטה |

*המספרים נספרו מהדיסק, ונבדקים: `factory/check_skills.py` נכשל ברגע שמספר שכתוב כאן מפסיק להתאים למה שיושב בפועל. מספרים שהועתקו ממסמך אחר יצאו שגויים שוב ושוב, ולכן הם כבר לא נסמכים על זיכרונו של אדם.*

---

### מסלול אפל (Apple Track)
כולל 17 סקילים: `ship-apple-app` · `app-store-deliver` · `app-store-metadata` · `app-store-review-compliance` · `app-store-reviews-responder` · `apple-credentials` · `code-signing-provisioning` · `apple-app-store-screenshots` · `appstore-media` · `apple-bug-flow-review` · `apple-hig-design-review` · `notarize-and-distribute` · `macos-direct-distribution` · `direct-licensing` · `app-icon-generator` · `aso-keywords` · `localization-i18n`.

**הערה:** למרות שחלקם נראים גנריים (כמו מחולל אייקונים או לוקליזציה), הם ספציפיים למערכת של אפל (למשל מתעסקים עם `.xcstrings` או שדות ASO שקיימים רק שם).

### מסלול אנדרואיד (Android Track)
כולל 10 סקילים: `play-store-ship` · `android-credentials` · `play-store-compliance` · `play-store-metadata` · `play-store-media` · `android-icon-generator` · `play-store-deliver` · `play-store-reviews-responder` · `android-run-device` · `android-localization`.

### חוצי-חנויות ומשותפים (Shared Track)
כולל 8 סקילים:
* **כלים כלליים:** `prepare-app-release` (המתזמר הראשי) · `launch-app` (השקה ראשונה) · `app-identity` (החלטת השם לכל החנויות) · `ui-strings` (הטקסט שבתוך האפליקציה).
* **סקילי האב:** `app-profile` · `store-metadata-writer` · `price-sync` · `privacy-scan` (מה הקוד עושה עם מידע, וטקסט המדיניות שנובע מזה).
אלה מופעלים תוך כדי עבודה על האפליקציה, אך כותבים נתונים הישר ל-Hub ולכן הם חייבים להיות משותפים ולא לשבת באחד משני המקומות.

### מסלול כתיבה (Writing Track)
כולל 6 סקילים. כל מה שלקוח קורא, בכל מקום שבו זה נוחת. נפרד מהמסלול המשותף כי גם אתר כותב טקסט, ואין לו צורך בסדר שחרור או במחירים.
* **המלאכה:** `writing-style` (איך כל משפט נכתב ונערך).
* **הכותבים:** `page-copy` (המילים של דף האפליקציה, קובץ אחד ב-Hub שהאתר בונה ממנו) · `translate-copy` (מה משפט אומר בשפה אחרת, ומילון המונחים של האפליקציה — המתרגם של כל משטח קורא לו).
* **הקוראים:** `copy-review` (מבקר טקסט אחד ולא משכתב דבר; הסקיל היחיד ששולח טקסט למודל אחר, ורק במילה של הבעלים) · `copy-audit` (האם המשטחים מסכימים זה עם זה).
* **המתזמר:** `content-flow` (הסדר, במלואו או כעדכון שאומר באילו טקסטים שינוי נוגע). ראו [ORCHESTRATION.he.md](ORCHESTRATION.he.md).

### מסלול עיצוב (Design Track)
כולל סקיל 1: `frontend-design`. גנרי לחלוטין ונדרש בכל מקום שבו נבנה ממשק משתמש (HTML/CSS ב-Capacitor או באתר).

### מסלול ווינדוס (Windows Track)
כולל 4 סקילים:
* **`windows-direct-distribution`** — מתקין לווינדוס שמורידים מהשרת שלך ומתעדכן לבד דרך WinSparkle, חתום באותו מפתח EdDSA של Sparkle במק, עם פיד משלו. החצי הווינדוסי של `macos-direct-distribution`. בלי חתימת Authenticode — בכוונה, לעת עתה.
* **`windows-local-build`** — אותו מתקין, נבנה במק בלי GitHub Actions: קומפילציה צולבת עם cargo-xwin ו-NSIS, ואז התקנה ובדיקה עצמית במכונת Parallels מקומית, x64 ו-arm64 זה לצד זה.
* **`microsoft-store-ship`** — ה-Microsoft Store, כחבילת MSIX שהחנות חותמת: השם והזהות מ-Partner Center, בנייה בלי מנגנון העדכון, חבילה שמותקנת ונבדקת במכונת ה-Windows, ומילוי ההגשה עד כפתור ההגשה.
* **`microsoft-store-media`** — התמונות של הליסטינג ב-Microsoft Store: צילומי דסקטופ בכל שפה, אריח 300×300 ותמונת hero, מצולמים מהאפליקציה שרצה במכונה הווירטואלית ומותאמים לכללי החנות. הכיתובים הם שדה טקסט, ואותם כותב `store-metadata-writer`.

מסלול נפרד, כי לריפו שיוצא רק לווינדוס אין שימוש ב-17 סקילי אפל.

### מסלול הכרזות (Announce Track)
כולל סקיל 1: `announce`. הפוסטים שמכריזים על גרסה, השקה או מאמר — Hacker News, Reddit, LinkedIn, X, Bluesky ועותקים ל-dev.to ול-Medium — נכתבים ממקור אמת אחד לתיקיית הקמפיינים ב-hub (לתיקייה שמוחרגת מגיט כשאין hub), ואז נבדקים מול הכללים המכניים של כל ערוץ ב-`check_drafts.py`: כותרת HN מעל 80 תווים, Markdown בתגובה ב-HN, עותק שה-front matter שלו לא ראשון או שאין לו canonical, Markdown בפוסט ב-LinkedIn. הוא מפרסם רק כשמבקשים — פוסט אחד בכל פעם, כל אחד אחרי "כן" מפורש, בדפדפן שהמשתמש כבר מחובר בו — ולעולם לא מתחבר בשם המשתמש ולא פותח חשבונות. מסלול נפרד, כי הוא נטען גם בריפואים שאינם אפליקציות בכלל.

### מסלול אתרים (Web Track)
כולל 6 סקילים: `page-builder` · `web-design-guidelines` · `web-seo` · `seo-strategist` · `article-writer` · `content-site-structure`. מיועדים למבנה דף, SEO וביקורות של אתרים — ובנוסף פריסת המבנה של אתר תוכן רב-לשוני, שהוא הסקיל היחיד כאן שרץ **רק כשמבקשים אותו בשם**: הוא כותב עץ תוכן שלם לריפו, ולכן אסור לו להתחיל רק מפני שהוזכר אתר.

החיפוש מחולק לשלושה סקילים, לכל אחד תפקיד אחד. `web-seo` הוא הטכנאי: מבקר את הדפים ולוקח את הקריאה. `seo-strategist` קורא את הקריאה מול יעד חשיפה שהבעלים אישר, מחליט מה הדבר הזול ביותר שיזיז אותו, מתכנן תוכן מתוך ביקוש אמיתי וכותב את שרטוט המאמר; הוא גם מחזיק תיאור מתוארך של האופן שבו חיפוש קלאסי, מנועי תשובות AI וסוכנים בוחרים מקורות, ובודק מחדש את העובדות שבו שסביר שהשתנו. `article-writer` כותב מהשרטוט המאושר — רק מחומר שקיים, בכל שפה שהאתר מפרסם בה — ומחזיר רשימת טענות ומקורותיהן. אף אחד מהשלושה אינו מניח שיש אפליקציה: אתר בלי מוצר בחנות משתמש בהם באותו אופן.

### `factory-setup`
סקיל אחד ו-hook אחד של `SessionStart`. **זה המסלול היחיד שדולק בכל מקום**, וזה בדיוק מה שהוא נועד לו: ריפו שבו איש לא הפעיל מסלול לא טוען סקילים, ונראה זהה לריפו שבו הסקילים החליטו שהם לא רלוונטיים. שניהם שתיקה. ה-hook אומר זאת פעם אחת לריפו, והסקיל מדליק את המסלולים הנכונים.

כש-RepoGuards מותקן, הסקילים `register-project` ו-`deploy` שלו עושים את אותה עבודה מרישום מרכזי, למי שעובד על הרבה ריפואים. אף אחד מהשניים אינו נדרש.

### סקילים מקומיים
לפרויקט יכולים להיות סקילים משלו, ב-`.claude/skills/` שלו. ריפו של אתר עשוי להחזיק את `add-app-to-site`, `translate-site`, `reference-page` — כל אחד מהם עורך אך ורק את הנכסים של אותו אתר, ולכן אין שום סיבה שייטענו במפעל או באפליקציה.

סקיל מקומי צריך להצהיר על מה שבבעלותו ב-`.claude/owns.json` של אותו ריפו, כדי שסשן שעומד במקום אחר ייחסם במקום לעקוף אותו בשקט. המפעל מדווח על כל סקיל מקומי שאין הצהרה שמכסה אותו.


---

## אפל ↔ אנדרואיד: מה משוקף ומה לא

| תפקיד | Apple | Android |
|---|---|---|
| בנייה והעלאה | `ship-apple-app` | `play-store-ship` |
| תעודות וחתימה | `apple-credentials` + `code-signing-provisioning` | `android-credentials` — אחד בלבד, כי באנדרואיד אין provisioning profiles |
| מדיניות החנות | `app-store-review-compliance` | `play-store-compliance` |
| קובצי הליסטינג | `app-store-metadata` | `play-store-metadata` |
| מסירת הליסטינג | `app-store-deliver` | `play-store-deliver` |
| מדיה | `appstore-media` (ייצור) + `apple-app-store-screenshots` (התאמת תמונה בודדת) | `play-store-media` — אחד בלבד, כי ל-Play אין טבלת גדלים לפי מכשיר |
| אייקונים | `app-icon-generator` | `android-icon-generator` |
| ביקורות משתמשים | `app-store-reviews-responder` | `play-store-reviews-responder` |
| ASO | `aso-keywords` — שדה 100 התווים הנסתר | אין: ל-Play אין שדה מילות מפתח. את הטקסט הגלוי שלה כותב `store-metadata-writer`, לפי הכללים שבקובץ `play.md` שלו |
| העלאת בילד למכשיר | — | `android-run-device` |
| ביקורת עיצוב | `apple-hig-design-review` | **פער.** אין כאן ביקורת Material או ביקורת נגישות לאנדרואיד |
| ביקורת באגים וזרימה | `apple-bug-flow-review` | `capacitor-bug-flow-review` מכסה מעטפת web; **אנדרואיד נייטיב הוא פער** |
| לוקליזציה בתוך האפליקציה | `localization-i18n` | `android-localization` ל-`strings.xml`; `capacitor-localization` ל-JS ול-HTML של מעטפת web |
| הפצה מחוץ לחנות | `macos-direct-distribution` (ה-target והעדכונים שלו) + `notarize-and-distribute` (כל גרסה) + `direct-licensing` (build בתשלום) | — אנדרואיד יוצא כאן דרך Play. ל-Windows יש מסלול משלו |

**שני הפערים אמיתיים, והם נקובים בשמם בכוונה.** טבלת שיקוף שהייתה משמיטה אותם בשקט הייתה נקראת כשלמות. במקום שבו סקיל קיים רק בצד אחד, הסקיל של אותו צד אומר זאת בפרק ה-Boundaries שלו.

**למה חלק מהתפקידים הם סקיל אחד וחלק שניים.** כל פיצול הוכרע מתוך מה שהעבודה באמת היא, ולא מתוך סימטריה. לאפל יש שני סקילי תעודות כי יצירת תעודה ואבחון בילד שמסרב להיחתם הן שתי עבודות שונות עם קלטים שונים; לאנדרואיד יש אחד כי יש שם ארטיפקט אחד. לאפל יש שני סקילי מדיה כי ייצור של סט שלם והתאמה של תמונה בודדת הם שני סדרי גודל של עבודה.

## מי הבעלים של מה

נושא אחד, בעלים אחד. כל השאר נשענים עליו. זו הטבלה שמכריעה לאיזה סקיל לפנות כששניים נראים סבירים — וכל סקיל אומר את אותו הדבר מצדו שלו, בפרק ה-`Boundaries` שלו.

| נושא | הבעלים | מי נשען עליו |
|---|---|---|
| שם האפליקציה, כותרת המשנה, התיאור הקצר של Google Play ובלוק הזהות ב-README | `app-identity` | כל סקילי המטא-דאטה, ה-ASO והמדיה; רץ לפני כולם |
| פרופיל המוצר שממנו נכתב הכול, ולאיזו משפחת קול האפליקציה שייכת | `app-profile` | שלושת הכותבים — `ui-strings`, `page-copy`, `store-metadata-writer` — וכן `translate-copy`, `copy-review`, `appstore-media` |
| טקסט הליסטינג לכל חנות — App Store, Google Play, Microsoft Store — מבריף אחד שהבעלים מאשר | `store-metadata-writer` | `app-store-metadata` ו-`play-store-metadata` מאחסנים ובודקים את הקבצים של החנות שלהם; `microsoft-store-ship` קורא את קובצי Microsoft שהכותב כתב |
| מה כל חנות מתירה, מציגה ודוחה | קובצי הכללים של `store-metadata-writer` — `apple.md`, `play.md`, `microsoft.md` | כל סקיל שמזכיר כלל של חנות מפנה לשם; אף אחד לא מנסח אותו מחדש |
| הקבצים של כל חנות והאימות שלהם | `app-store-metadata` · `play-store-metadata` | שני סקילי המסירה קוראים את מה שהם מפיקים. ל-Microsoft Store אין סקיל כזה: הכותב כותב את הקבצים שלה |
| העלאת ליסטינג | `app-store-deliver` · `play-store-deliver` · `microsoft-store-ship` | אף אחד — הם משטח השליחה |
| בנייה, חתימה והעלאה של בינארי | `ship-apple-app` · `play-store-ship` · `microsoft-store-ship` | אף אחד |
| עץ המדיה הקנוני | `appstore-media` | `apple-app-store-screenshots` כותב לתוכו; סקילי המסירה מרכיבים ממנו |
| צילומי המסך והתמונות של Microsoft Store | `microsoft-store-media` | `store-metadata-writer` כותב את הכיתובים שלהם; `microsoft-store-ship` מעלה אותם |
| מה אומר חלון העדכון של הורדה ישירה | `store-metadata-writer` (ההערות, ב-`store/direct/`) | `macos-direct-distribution` · `windows-direct-distribution` מכניסים אותן ל-appcast |
| שדה מילות המפתח בן 100 התווים | `aso-keywords` | `app-store-metadata` כותב את מה שהוא מכריע; `store-metadata-writer` מקבל ממנו את המונחים שכל שדה גלוי צריך לשאת, וכותב את הטקסט |
| תעודות ופרטי גישה | `apple-credentials` · `android-credentials` | כל סקיל שחותם או מעלה |
| מחיר, בכל מקום שבו הוא מופיע | `price-sync` | אף אחד — והוא לעולם לא משנה מחיר |
| גרסה ישירה בתשלום, מהקופה ועד מפתח הרישיון | `direct-licensing` | `macos-direct-distribution` מעביר אליו; `price-sync` מפיץ את המחיר שהוא רושם |
| איך נכתב כל משפט שמופנה ללקוח | `writing-style`, והקובץ `human-voice.md` שלו | כל סקיל שכותב טקסט קורא אותו לפני הניסוח ומריץ אותו אחריו |
| איך נשמע כל סוג מוצר | הקובץ `voice-families.md` של `writing-style` — חמישה כרטיסים | כל כותב קורא את הכרטיס שהפרופיל נוקב בו. `PRODUCT.md` של פרויקט רק משייך אפליקציות למשפחות, ויכול להוסיף כרטיס |
| ניסוח המקור של המחרוזות שבתוך האפליקציה | `ui-strings` | `translate-copy` כותב אותו בכל שפה; `localization-i18n` · `android-localization` · `capacitor-localization` מציבים אותו |
| איך טקסט ממשק צריך להיראות בכל פלטפורמה | קובצי הפלטפורמה של `ui-strings` — `apple.md`, `android.md`, `windows.md` | `ui-strings`; שני סקילי ה-compliance שופטים את התוצאה |
| מה משפט אומר בשפה אחרת, ומילון המונחים של האפליקציה | `translate-copy` | המתרגם של כל משטח מוסר לו את המחרוזות וכותב את מה שחוזר |
| המילים של דף האפליקציה באתר — כולל משפט הכרטיס, ה-hero ומחרוזות ה-meta | `page-copy` | הסקיל של האתר בונה מהן; הוא לא כותב אותן. `copy-audit` משווה את האתר אליהן |
| ביקורת על כל טקסט שלקוח קורא | `copy-review` | כל סקיל כותב קורא לו; הוא לא משכתב דבר |
| מה האפליקציה עושה במידע, וטקסט הפרטיות | `privacy-scan` | האתר בונה ממנו את הדף; שני סקילי הציות ממלאים את טופסי החנויות |
| האם המשטחים של אפליקציה מסכימים זה עם זה | `copy-audit` | אף אחד — הוא מדווח, והבעלים של כל משטח מתקן |
| הסדר שבו שחרור גרסה מתרחש | `prepare-app-release` (עדכון) · `launch-app` (השקה ראשונה) | הם מניעים את כל השאר |
| הסדר שבו הטקסטים נכתבים, ואילו טקסטים שינוי נוגע בהם | `content-flow` | שני מתזמרי השחרור קוראים לו בשלב הטקסט שלהם |

איך סקילי הטקסט מוסרים עבודה זה לזה, איפה כל כלל נמצא ואיך משנים אותו:
[docs/maintenance/2-copy-system.he.md](docs/maintenance/2-copy-system.he.md).

---

## נתיב מיוחד: Capacitor

אפליקציות Capacitor הן אפליקציות web בתוך מעטפת נייטיב, וסקילי האיכות הסטנדרטיים של אפל — שמחפשים קבצי `.strings` וממשק נייטיב — פשוט לא חלים עליהן. מכאן המסלול הייעודי:

* **`capacitor-localization`** — בודק מחרוזות ב-JavaScript ובתבניות ה-HTML, מזהה שגיאות תרגום אילמות (כמו מפתח עברית שמוצג למשתמש אנגלי) ובודק אחאות של תבניות שפה ולא סתם קרבה.
* **`capacitor-bug-flow-review`** — ה-QA של התפר שבין ה-Web למעטפת המובייל, מכיל קטלוג של מלכודות Capacitor מוכרות (למשל היעדר Web Share ב-Android WebView או צווארי בקבוק מוכרים של ביצועים) וכולל הנחיות כיצד לבדוק את ה-WebView דרך דפדפן שולחני.
