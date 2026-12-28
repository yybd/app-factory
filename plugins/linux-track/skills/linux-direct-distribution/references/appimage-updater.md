# Tauri's updater on Linux — what the documentation says, and what it leaves open

**Not tested.** Everything here is from Tauri's documentation, read 2026-12-28
(`v2.tauri.app/plugin/updater/`, `v2.tauri.app/distribute/appimage/`). No AppImage has
been updated through this skill. Correct this file from the first release.

## What is documented

- **On Linux the updater works with the AppImage.** The Linux section describes only
  that: the normal AppImage under `target/release/bundle/appimage/` is the update
  artefact, and the updater re-uses it. The page does not describe updating a deb or an
  rpm.
- **The artefacts** are `<app>.AppImage` and `<app>.AppImage.sig`. The older
  `.AppImage.tar.gz` form appears only under `createUpdaterArtifacts: "v1Compatible"`.
- **`bundle.createUpdaterArtifacts: true`** tells the bundler to make them; the
  documentation says the setting will be removed in v3.
- **The key** is made with the CLI's `signer generate` command. At build time the
  private key is read from `TAURI_SIGNING_PRIVATE_KEY` — the key's content or a file
  path — and its password from `TAURI_SIGNING_PRIVATE_KEY_PASSWORD`. `.env` files do
  not work.
- **`plugins.updater.pubkey`** is the public key's content. It cannot be a file path.
- **`plugins.updater.endpoints`** is an array of URLs. TLS is enforced in a release
  build; `dangerousInsecureTransportProtocol` exists and is not for shipping.
- **The static feed** needs `version`, and per platform `url` and `signature`;
  `notes` and `pub_date` are optional. Platform keys are `OS-ARCH`, with `ARCH` one of
  `x86_64`, `aarch64`, `i686`, `armv7`. The example shows `linux-x86_64`.
- **`signature` is the content of the `.sig` file.** A path or a URL does not work.
- **An AppImage grows** from a few MB to 70 MB and more, must be built on the oldest
  system supported, and for ARM only on ARM.

## What it leaves open — settle each on the first release

- **`linux-aarch64`** follows the format rule and is not shown in an example.
- **Signing after the build.** The skill signs on the Mac with `tauri signer sign`,
  so the private key never enters the VM. The documented path signs during the build.
  If a signature made afterwards is refused, the fallback is to pass the key into the
  build root for that one command — and then say so in the report.
- **One Linux feed beside other platforms' feeds.** An app that uses Sparkle on the Mac
  and WinSparkle on Windows has no other use for Tauri's updater; the plugin is added
  for Linux alone, and its config sits in `tauri.linux.conf.json`. Whether the plugin
  can be compiled in for Linux only without touching the other builds depends on how
  the app registers plugins.
- **Where the AppImage sits.** The updater replaces the file the app was started from.
  A file in a folder the user cannot write to (`/opt`, a read-only mount) cannot be
  replaced; what the user sees then is unknown.
- **deb and AppImage from one binary.** The app must ask the updater only when it runs
  as an AppImage. The AppImage runtime sets `APPIMAGE` to the file's path; test that
  the deb build never reaches the updater.
- **The update window's text.** `notes` in the feed is what the plugin hands the app;
  what is shown is the app's own dialog.

## The order of a release

1. Build and check both AppImages (`linux-local-build`), licence check passed.
2. Sign each; a `.sig` appears beside it.
3. `make_latest_json.py` → `latest.json`.
4. Upload the AppImages — versioned names, never written over — and read them back.
5. Replace `latest.json` **last**, and read it back.

A feed that is up before its files sends every running copy to a 404; a file replaced
under the same name fails every signature check.
