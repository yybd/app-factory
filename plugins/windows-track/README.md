# windows-track

Windows, outside any store: an installer downloaded from your own server that
updates itself, built and tested on a Mac without Windows CI. The Windows half of
macOS direct distribution — enable it in a desktop app repo that ships on Windows,
alone or beside apple-track.

<!-- generated:track -->
*Generated from the skills themselves by `factory/render_track_readmes.py` —
edit a skill, not this table.*

## The 4 skills

| Skill | What it is for | scripts | refs |
|---|---|---|---|
| `microsoft-store-media` | Produce and check the images a Microsoft Store listing shows — desktop screenshots in every listing language, the 300x300 app tile, and the optiona… |  |  |
| `microsoft-store-ship` | Take a Windows desktop app (Tauri first) to the Microsoft Store as an MSIX, from a Mac: reserve the name in Partner Center, build without the updat… | 1 | 2 |
| `windows-direct-distribution` | Give a Windows desktop app (Tauri first) automatic updates outside any store: WinSparkle loaded at runtime, the NSIS installer signed with the same… | 2 | 1 |
| `windows-local-build` | Build a Tauri app's Windows version on a Mac and test it in a local VM, with no GitHub Actions and no Windows PC: cross-compile the exe and NSIS in… | 1 | 1 |

**What it costs.** 2,942 characters of description ≈ 735 tokens, in every session
that enables this track. A skill's body is read only when the skill fires; its description
is in context always.

**What it needs on the machine**, from the scripts that call it: `ImageMagick`, `node / npm`.
<!-- /generated:track -->
