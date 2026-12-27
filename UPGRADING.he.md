*[English](UPGRADING.md) · עברית*

# שדרוג

מה מפסיק לעבוד כשעוברים לגרסה חדשה, איך מבחינים בזה, ומה עושים. ב-[יומן השינויים](CHANGELOG.md)
כתוב כל מה שהשתנה; כאן כתוב רק מה שדורש ממך פעולה. הגרסה החדשה ביותר ראשונה.

## איך משדרגים

```bash
claude plugin marketplace update app-factory
```

```bash
claude plugin update <track>@app-factory
```

את השורה השנייה מריצים פעם אחת לכל מסלול מותקן, ואז פותחים סשן חדש: סשן פתוח ממשיך
להחזיק את הסקילים שטען. מי שעובד מתוך עותק של הריפו הזה מריץ `python3 factory/deploy.py`,
שעושה את הכול, ו-`python3 factory/deploy.py --check` אומר מה עוד לא עודכן.

## 0.25.0 ← 0.26.0

הגרסה הזאת מעבירה כל מילה על אפליקציה למסלול אחד — נכתבת ב-hub, עוברת ביקורת, ורק אז
נבנית — ומסירה את מה שנשמר בשביל המבנה הישן. רוב הרשימה שלמטה היא עבודה חד-פעמית לריפו
או לאפליקציה.

### 1. שני סקילים עברו למסלול חדש: מפעילים את `writing-track`

`writing-style` ו-`copy-audit` עברו מ-`shared-track` למסלול החדש `writing-track`, שמכיל גם
את `page-copy`, `translate-copy`, `copy-review` ו-`content-flow`.

- **איך מבחינים:** `writing-style` או `copy-audit` לא מוצעים בריפו שבו היו קודם; סקיל
  לוקליזציה או מטא-דאטה נעצר בשלב התרגום ואומר ש-`translate-copy` לא זמין.
- **מה עושים:** בכל ריפו שיש בו `shared-track`, `web-track` או מסלול פלטפורמה, מריצים
  `python3 factory/enable.py` (הוא מציע עכשיו את `writing-track`), מריצים את שורת
  `claude plugin install writing-track@app-factory` שהוא מדפיס, ושומרים בקומיט את
  `.claude/settings.json` של הריפו.
- **אם סקריפט שלך קורא למודד הטקסט:** `measure_copy.py` נמצא עכשיו בסקיל `writing-style`
  של `writing-track`, ולא של `shared-track`.

### 2. תרגום דורש את `writing-track`

`localization-i18n`, `android-localization`, `capacitor-localization`, `app-store-metadata`
ו-`play-store-metadata` כבר לא מחליטים מה אומר משפט מתורגם. הם מוסרים את המחרוזות
ל-`translate-copy` ומציבים את מה שחוזר. אין יותר מסלול של "תרגם כאן במקום".

- **מה עושים:** מפעילים את `writing-track` לצד כל מסלול פלטפורמה (סעיף 1).

### 3. בלוק הזהות ב-README מקבל שדה; הפרופיל מאבד מחרוזות

השם וכותרת המשנה נמצאים רק ב-README של האפליקציה. התיאור הקצר של Google Play מצטרף
אליהם, והפרופיל כבר לא מחזיק אותו, וגם לא את משפט הכרטיס, שורת ה-hero ותיאור ה-meta של
האתר.

- **איך מבחינים:** `store-metadata-writer` או `play-store-metadata` מדווחים שאין תיאור קצר
  ל-Play באפליקציה שיוצאת ב-Google Play.
- **מה עושים:** מריצים `app-identity` על האפליקציה; הוא מוסיף את `Play short description`
  לבלוק הזהות ב-README. ב-*Derived copy* שבפרופיל מוחקים את משפט הכרטיס, את התיאור הקצר
  ואת שורת ה-hero, ומוסיפים את השדה החדש `Promo line` (עד 170 תווים), שממנו נכתב הטקסט
  הפרסומי ב-App Store — או מריצים שוב את `app-profile`, שעושה את שניהם.

### 4. דף האפליקציה נכתב ב-hub, ו-`copy-audit` משווה אליו

המילים של דף האפליקציה באתר הן של `page-copy`, בקובץ `<slug>/site/page.md` (ובקובץ
`page.<lang>.md` לכל שפה). `copy-audit` משווה את האתר לקובץ הזה, ולשום דבר אחר.

- **איך מבחינים:** `copy-audit` מדווח ממצא `site-copy` אחד לכל אפליקציה שנמצאת באתר ואין
  לה `site/page.md`, ולא משווה את נוסח הדף שלה. עובדות — מחיר, מספר שפות, שם ישן —
  עדיין נבדקות.
- **מה עושים:** מריצים `content-flow` על האפליקציה (או `page-copy` לבדו). אפליקציה
  שהפרופיל שלה מסמן שהוסרה לא מקבלת ממצא.

### 5. `launch-app` דורש hub

הוא קרא את מסלולי ההפצה מהפרופיל, שנמצא ב-hub, כך ש"אופציונלי" מעולם לא היה נכון. הקובץ
`LAUNCH.md` בריפו של האפליקציה כבר לא נכתב ולא נקרא.

- **איך מבחינים:** `launch-app` נעצר מיד כש-`$APP_HUB` לא מוגדר.
- **מה עושים:** `python3 factory/init_hub.py --create`, ואז מתחילים את ההשקה שוב. השקה
  שהייתה באמצע בתוך `LAUNCH.md`: מעתיקים את המצב שלה לקובץ ש-`launch-app` יוצר ב-hub,
  ומוחקים את הישן.

### 6. כל סקיל מדווח, וטקסט עובר ביקורת לפני השלב הבא

כל סקיל מסתיים ב-`Report`; אלה שכותבים טקסט ללקוח מוסיפים אותו ל-`<slug>/content-log.md`
ב-hub (ל-`CONTENT-LOG.md` בריפו של האפליקציה כשאין hub) וחותמים את הקובץ שכתבו.
`store-metadata-writer`, `ui-strings` ו-`page-copy` מסתיימים ב-`copy-review`, ומתזמר
ממשיך רק כשהביקורת האחרונה על הטקסט אומרת *passed*. החוזה נמצא ב-
[docs/contracts/content.he.md](docs/contracts/content.he.md).

- **איך מבחינים:** קובץ `content-log.md` חדש לכל אפליקציה; `content-flow` או מתזמר שחרור
  נעצרים על טקסט שאין לו ביקורת, או שהביקורת שלו ישנה מהטקסט.
- **מה עושים:** אין מה להגדיר. שומרים את היומן בקומיט יחד עם הטקסט שהוא מתאר. ביקורת
  במודל ממשפחה אחרת רצה רק כשאתה אומר.
- **אם יש לך סקילים משלך ב-fork:** `factory/check_skills.py` נכשל עכשיו על `SKILL.md`
  שאין בו חלק `## Report` לפני `## Boundaries`.

### 7. `aso-keywords` מוסר מונחים ולא מנסח טקסט

שלב 6 מוסר ל-`store-metadata-writer` את המונחים שכל שדה גלוי צריך לשאת; שלב 5 מציע שם
וכותרת משנה, ו-`app-identity` מחליט עליהם. סקריפט הבדיקה הישן הוסר.

- **איך מבחינים:** פקודה או הערה שלך שמריצה את `analyze_keywords.py` נכשלת.
- **מה עושים:** משתמשים ב-`allocate.py --check --metadata <root> --cc <storefront>`; הוא
  מריץ את אותה בדיקה.

### 8. Apple: ייצוא לחנות נחתם אוטומטית, ושני מבנים ישנים לא נקראים

- **ייצוא.** ייצוא ל-App Store — iOS, וגם בנייה ל-Mac App Store מפרויקט Xcode רגיל —
  משתמש ב-`signingStyle: automatic` עם `-allowProvisioningUpdates` ומפתח ה-API של
  App Store Connect. פרופיל ידני נשאר רק לבנייה של Tauri ל-Mac App Store. החצי של Mac
  הוחלט ב-2026-12-27 ועוד לא אומת בייצוא אמיתי: אם הייצוא שלך נכשל, המתכון לפרופיל ידני
  עדיין נמצא ב-`code-signing-provisioning`. **מה עושים:** מסירים את `signingStyle: manual`
  ואת מפת `provisioningProfiles` מקובץ אפשרויות ייצוא שאתה מחזיק לשני המקרים האלה.
- **צילומי מסך.** הסנכרון של `app-store-deliver` כבר לא קורא תיקייה שטוחה
  `store/apple/screenshots/<locale>/` ב-hub. **איך מבחינים:** הסנכרון מזהיר ששפה תעלה
  בלי צילומים. **מה עושים:** מעבירים את התמונות לעץ המדיה של האפליקציה, שאליו
  `appstore-media` כותב.
- **רכישות בתוך האפליקציה.** `provision_iap.rb` יוצר מוצר חדש רק מ-`product.txt` שבנוי
  משורות `key: value` ויש בו `reference_name:`. **איך מבחינים:** הוא נעצר ונוקב בשורה
  החסרה. מוצר שכבר קיים ב-App Store Connect לא מושפע. **מה עושים:** מריצים
  `store-metadata-writer` שיכתוב את הקובץ מחדש, או מוסיפים את השורה.
- **הערות לבודק.** `app-store-review-compliance` כותב אותן ל-
  `<slug>/store/apple/metadata/review_information/` ב-hub, שם סנכרון לא מוחק אותן.
  **מה עושים:** מעבירים הערות שנשמרו רק בעץ `fastlane/` של הריפו.

### 9. אתר: כלל אחד לשפות, והאתר אומר מהן הפקודות שלו

- `page-builder` כבר לא מציע מחליף שפה שמחליף טקסט בדפדפן. לכל שפה כתובת משלה, והתוכן
  שלה נמצא ב-HTML המוגש. דף שכבר נבנה בדרך האחרת ממשיך לעבוד; הסקיל לא יתכנן דף חדש
  כזה.
- `web-seo` לא נוקב בפקודות של אתר מסוים. **איך מבחינים:** הוא מדווח על sitemap חסר או
  על פריסה תקועה בלי לנקוב בפקודה שמתקנת. **מה עושים:** מוסיפים את `sitemap_command`,
  `verify_command`, `analytics_script` ו-`conversion_events` לקובץ `.claude/seo-site.json`
  של האתר, כפי שהם מפורטים ב-[site-descriptor.md](plugins/web-track/skills/web-seo/references/site-descriptor.md).

### מה לא נכתב מחדש בכוונה כשמריצים אפליקציה שוב

הרצת `content-flow` על אפליקציה שכבר חיה משאירה שלושה דברים כפי שהם: השם וכותרת המשנה
(`app-identity` משנה אותם רק איתך), שדות מילות המפתח ורשומת הניסויים שלהם
(`aso-keywords`), ומילון המונחים של האפליקציה (`translate-copy`).
