# What a Tauri app meets on Linux — WebKitGTK

On Linux the window is drawn by WebKitGTK. It is WebKit, like the Mac's, but on GTK,
with the desktop's font settings, GTK's dialogs and the system's dictionaries. Three
things were learned in one app that lays out pages of text; each is here with what was
measured and what fixed it. They are facts about that app on WebKitGTK 2.52 — check
them against yours before copying a fix.

## Hinting moves text

A Linux desktop may round each letter to whole pixels of the screen (hinting). Letters
then are not as wide as the font says, and anything that measured the text elsewhere —
a layout computed in the app, a page that must break where it breaks on the Mac — is
wrong. Measured: lines moved by up to **26px**; with hinting off, every line was within
0.32px, apart from lines with digits and one with a character no font had.

The app turns it off **for its own process only**, at start, before the window:

```rust
#[cfg(target_os = "linux")]
fn letters_as_designed() {
    use gtk::prelude::GtkSettingsExt;
    if let Some(settings) = gtk::Settings::default() {
        settings.set_gtk_xft_hinting(0);
        settings.set_gtk_xft_hintstyle(Some("hintnone"));
    }
}
```

`gtk` is already in the build through Tauri; name it under
`[target.'cfg(target_os = "linux")'.dependencies]` at the version Tauri uses. An app
that only shows a form does not need this. An app whose line breaks must match another
platform does.

**Digits inside right-to-left text** were too wide in that app even so, by up to 12px
on some hundreds of lines, and the invisible mark that fixes it in other engines did
not help here. That one was solved in the app's own drawing, and is named only so the
symptom is recognised.

## Printing goes through GTK

There is no print dialog of the web view's to rely on. The app that already makes its
own PDF opens **GTK's print dialog** (`GtkPrintUnixDialog`) and hands the PDF to the
printer as it is (`GtkPrintJob` with a source file): CUPS reads PDF, so nothing is
drawn a second time. The Rust `gtk` crate does not expose this part, so the calls are
declared by hand against `gtk-3`. Checked there: printing to a file. **Not checked: the
dialog itself with a person at it, and a real printer.**

## Spelling is Enchant, if the computer has it

WebKitGTK comes with Enchant, which reads whatever dictionaries the user installed
(hunspell's and others). An app that checks spelling itself can load
`libenchant-2.so.2` **at run time, only when spelling is asked for** — so a computer
without it gets everything else, and the message says there is no dictionary rather
than failing.

- Measured with two hunspell dictionaries: 3,000 words in 7 ms.
- **A dictionary has a licence of its own.** One Hebrew dictionary is under the AGPL:
  the app neither ships it nor depends on it, and a user who installs it in the system
  gets Hebrew spelling. Do not add a dictionary to the deb's `Depends` or to an
  AppImage without reading its licence.
- Inside an AppImage the packed Enchant finds the system's own Enchant providers and
  dictionaries when they are installed; without them there is no dictionary, and the
  app should say so. Checked in one app at the level of the library, on ARM, not
  through the window.
