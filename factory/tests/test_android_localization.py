"""android-localization's scanner — strings.xml across locales, against the default.

    python3 factory/tests/test_android_localization.py

What is pinned here: that a key a locale lacks, an extra key, an empty or untranslated
value, format arguments that differ, a <plurals> missing a category its language needs,
an unescaped apostrophe, a string-array of a different length, one language in two
folders, a per-app language list that misses a shipped language, a build filter that drops
one, a key used in code but never defined and literal UI text in Kotlin and layouts are
each reported; that a translatable="false" key is never asked for; that a correct project
reports nothing; and that a Capacitor shell is named as one. Every project here is a
temporary fixture.
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(REPO, "plugins", "android-track", "skills", "android-localization",
                      "scripts", "scan_android_strings.py")

HEAD = '<?xml version="1.0" encoding="utf-8"?>\n<resources xmlns:tools="http://schemas.android.com/tools">\n'
TAIL = "</resources>\n"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def res(root, folder, body, name="strings.xml"):
    write(os.path.join(root, "app", "src", "main", "res", folder, name), HEAD + body + TAIL)


def drifted(root):
    res(root, "values", '''
    <string name="app_name">Notes</string>
    <string name="scheme" translatable="false">com.example.notes</string>
    <string name="greeting">Hello, %1$s! You have %2$d notes.</string>
    <string name="save">Save the note</string>
    <string name="delete_confirm">Delete this note?</string>
    <string name="unused_one">Never shown anywhere</string>
    <plurals name="notes_count">
        <item quantity="one">%d note</item>
        <item quantity="other">%d notes</item>
    </plurals>
    <string-array name="sorts"><item>Newest</item><item>Oldest</item><item>Title</item></string-array>
''')
    res(root, "values-fr", '''
    <string name="app_name">Notes</string>
    <string name="greeting">Bonjour, %1$s ! Vous avez %2$s notes.</string>
    <string name="save">Save the note</string>
    <string name="delete_confirm">L'effacer ?</string>
    <string name="leftover">Ancienne chaîne</string>
    <plurals name="notes_count"><item quantity="one">%d note</item></plurals>
    <string-array name="sorts"><item>Récent</item><item>Ancien</item></string-array>
''')
    res(root, "values-iw", '''
    <string name="app_name">פתקים</string>
    <string name="greeting">שלום %1$s, יש לך %2$d פתקים.</string>
    <string name="save">שמירת הפתק</string>
    <string name="delete_confirm"></string>
    <plurals name="notes_count"><item quantity="one">פתק אחד</item><item quantity="other">%d פתקים</item></plurals>
    <string-array name="sorts"><item>חדש</item><item>ישן</item><item>כותרת</item></string-array>
''')
    res(root, "values-he", '<string name="app_name">פתקים</string>\n')
    res(root, "values-night", '<string name="night_only">x</string>\n', name="themes.xml")
    write(os.path.join(root, "app", "src", "main", "res", "xml", "locales_config.xml"),
          '<?xml version="1.0" encoding="utf-8"?>\n'
          '<locale-config xmlns:android="http://schemas.android.com/apk/res/android">\n'
          '  <locale android:name="en"/>\n  <locale android:name="iw"/>\n</locale-config>\n')
    write(os.path.join(root, "app", "src", "main", "AndroidManifest.xml"),
          '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'
          '  <application android:label="@string/app_name" android:localeConfig="@xml/locales_config"/>\n'
          '</manifest>\n')
    write(os.path.join(root, "app", "build.gradle.kts"),
          'android {\n  defaultConfig {\n    resourceConfigurations += listOf("en", "iw")\n  }\n}\n')
    write(os.path.join(root, "app", "src", "main", "java", "com", "example", "Main.kt"),
          'fun Screen() {\n  Text(stringResource(R.string.greeting))\n  Text("Sync now")\n'
          '  Button(onClick = {}) { Text(stringResource(R.string.save)) }\n'
          '  val q = pluralStringResource(R.plurals.notes_count, 2, 2)\n'
          '  val s = stringArrayResource(R.array.sorts)\n'
          '  val d = getString(R.string.delete_confirm)\n'
          '  val m = getString(R.string.missing_key)\n}\n')
    write(os.path.join(root, "app", "src", "main", "res", "layout", "main.xml"),
          '<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android">\n'
          '  <TextView android:text="Welcome back"/>\n  <TextView android:text="@string/save"/>\n'
          '</LinearLayout>\n')


def clean(root):
    res(root, "values", '''
    <string name="app_name">Notes</string>
    <string name="greeting">Hello, %1$s!</string>
    <plurals name="notes_count"><item quantity="one">%d note</item><item quantity="other">%d notes</item></plurals>
''')
    res(root, "values-iw", '''
    <string name="app_name">פתקים</string>
    <string name="greeting">שלום, %1$s!</string>
    <plurals name="notes_count"><item quantity="one">פתק אחד</item><item quantity="two">שני פתקים</item><item quantity="other">%d פתקים</item></plurals>
''')
    write(os.path.join(root, "app", "src", "main", "res", "xml", "locales_config.xml"),
          '<locale-config xmlns:android="http://schemas.android.com/apk/res/android">'
          '<locale android:name="en"/><locale android:name="iw"/></locale-config>\n')
    write(os.path.join(root, "app", "src", "main", "AndroidManifest.xml"),
          '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
          '<application android:label="@string/app_name" android:localeConfig="@xml/locales_config"/></manifest>\n')
    write(os.path.join(root, "app", "src", "main", "java", "Main.kt"),
          'fun S() { Text(stringResource(R.string.greeting)); pluralStringResource(R.plurals.notes_count, 1, 1) }\n')


def run(root):
    r = subprocess.run([sys.executable, SCRIPT, root], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    fails = 0

    def check(ok, label, out=""):
        nonlocal fails
        fails += 0 if ok else 1
        print(f"{'✓' if ok else '✗'} {label}" + (f"   [{out[:1500]}]" if out and not ok else ""))

    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "drifted")
        drifted(p)
        code, out = run(p)
        check(code == 0, "the scan runs over a project", out)
        check("values-fr: 1 key(s) the default has: unused_one" in out,
              "a key a locale lacks is reported", out)
        check("scheme" not in out.split("values-fr: 1 key")[1].split("\n")[0],
              "a translatable=\"false\" key is never asked for", out)
        check("values-fr: 1 key(s) the default lacks (never shown): leftover" in out,
              "a key the default lacks is reported", out)
        check("values-fr: 1 value(s) identical to the default: save" in out,
              "an untranslated value is reported", out)
        check("app_name" not in out.split("identical to the default:")[1].split("\n")[0],
              "a short name left the same is not called untranslated", out)
        check("values-iw: 1 empty value(s): delete_confirm" in out, "an empty value is reported", out)
        check("values-fr greeting: takes 1s, 2s; the default takes 1s, 2d" in out,
              "format arguments that differ are reported", out)
        check("values-fr notes_count: no `other` item" in out, "a plurals without other is reported", out)
        check("values-iw notes_count: he has the categories one, other, two; missing two" in out
              or "values-iw notes_count: iw has the categories one, other, two; missing two" in out,
              "a plural category Hebrew needs is reported", out)
        check("values-fr delete_confirm: an apostrophe not escaped" in out,
              "an unescaped apostrophe is reported", out)
        check("values-fr sorts: 2 item(s); the default has 3" in out,
              "a string-array of a different length is reported", out)
        check("values-iw and values-he are the same language in two folders" in out,
              "one language in two folders is reported", out)
        check("locales_config.xml: lacks fr, which ships in values-fr" in out,
              "the per-app language list missing a shipped language is reported", out)
        check("the build keeps only en, iw; values-fr never reach the APK" in out,
              "a build filter that drops a shipped language is reported", out)
        check("used but not defined in values/: missing_key" in out,
              "a key used in code and never defined is reported", out)
        check("unused_one" in out.split("defined and never referenced")[1].split("\n")[0],
              "a key defined and never used is reported", out)
        check('Main.kt:3 "Sync now"' in out, "literal text in Kotlin is reported", out)
        check('main.xml:2 "Welcome back"' in out and "main.xml:3" not in out,
              "literal text in a layout is reported, a @string reference is not", out)
        check("night_only" not in out, "a values-night folder is not read as a language", out)
        check("Note:" not in out, "a native project is not called a wrapper", out)

        c = os.path.join(t, "clean")
        clean(c)
        code, out = run(c)
        check("0 candidate(s)" in out, "a correct project reports nothing", out)

        cap = os.path.join(t, "cap")
        write(os.path.join(cap, "capacitor.config.json"), "{}")
        res(os.path.join(cap, "android"), "values",
            '<string name="app_name">Notes</string><string name="package_name">com.example.notes</string>')
        res(os.path.join(cap, "android"), "values-iw", '<string name="app_name">פתקים</string>')
        code, out = run(os.path.join(cap, "android"))
        check("this is a Capacitor project" in out and "capacitor-localization" in out,
              "a Capacitor shell is named, and its web layer handed over", out)
        check('package_name hold(s) an identifier, not text' in out and "1 key(s) the default has" not in out,
              "an identifier in strings.xml is called plumbing, not a missing translation", out)

        code, out = run(os.path.join(t, "nothing-here"))
        check(code == 2, "a folder that is not a project is refused", out)

    print(f"\n{'✗' if fails else '✓'} {fails} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
