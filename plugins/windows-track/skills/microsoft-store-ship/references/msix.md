# The MSIX package — the facts and their reasons

Measured on one app (Tauri 2, a Node sidecar that talks to players on the home network),
in a Windows 11 ARM64 VM, in December 2026. Facts from Microsoft's documentation are
linked; the rest is what that package did.

## What you see, why, and what fixes it

Everything that went wrong on the first app, by its symptom. "Script" means `msix.sh`
already handles it.

| You see | Cause | Fix |
|---|---|---|
| a plain grey square in the taskbar | the icon index was built from inside `Assets` | script; [the tools](#the-tools) |
| a coloured plate behind the icon | no `altform-unplated` icons | script |
| "could not start its server", while the server is running | the app's own time limit is too short | wait 120 s on Windows, and fail at once if the process exits; [start-up](#start-up-time) |
| Windows asks to allow the sidecar on the network | no rule in the manifest, or one without the public profile | `Profile="all"`; [the firewall](#the-firewall) |
| Windows asks to allow the main exe, which serves nothing | a free-port crate (`portpicker`) tries every interface | bind `127.0.0.1:0` |
| a `Block` rule, or a rule the manifest lacks, straight after a reinstall | left from an earlier run's prompt; it outlives the package | script removes them in `install-test` |
| more than one `.pri` in the package | the default config splits the icon scales | script |
| a packaged app does not open, with no error | it was started from an elevated shell | start it as the signed-in user; `check` does |
| `PrlJob_GetResult: Invalid argument`, or "no answer from the VM" | the VM was busy or locked, or another session was using it | run the same step again |
| the version changes between two builds | another session raised it in the shared checkout | a worktree of your own |
| the app opens with real data in a test install | it uses the direct version's files under `%APPDATA%` | back them up before the first run |

Measured, for comparison: a package of 26 MB; the window after 8–24 s once the limit was
raised, on a VM with an ARM processor; 50 s or more while the Mac was busy building.

## Identity and version

- `Identity/Name`, `Identity/Publisher` and `PublisherDisplayName` come from Partner
  Center → Product identity, and are compared
  [case and punctuation included](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/app-package-requirements).
- The manifest's `DisplayName` must be one of the names reserved for the product. It is the
  app's `productName` unless `identity.json` sets `displayName`: set it when the reserved
  name differs from it, as when the plain name was taken and a longer one was reserved.
- The version has four parts. The first cannot be 0 and the fourth must be 0.
- The package goes up unsigned. The Store signs it after certification.

## The tools

`makepri` (indexes the icons) and `makeappx` (packs and validates) run only on Windows.
Both are in the `Microsoft.Windows.SDK.BuildTools` NuGet package, so the VM needs no SDK
installed. The script runs them from the VM's own disk; over a Parallels share they are
slow and lock files.

`makepri createconfig` writes a config that splits each icon scale into its own `.pri`.
Those are for a bundle's resource packages; in a single package only `resources.pri` is
wanted. The script drops the `autoResourcePackage` lines.

The `targetsize-*_altform-unplated` icons are what the taskbar uses. Without them Windows
draws a coloured plate behind the icon. The script makes
[every size Microsoft lists](https://learn.microsoft.com/en-us/windows/apps/design/style/iconography/app-icon-construction).

**A plain grey square in the taskbar means the index does not know the icon.** Names in
`resources.pri` start at the folder given to `makepri new /pr`. Built from inside
`Assets`, the index says `Square44x44Logo.png` while the manifest asks for
`Assets\Square44x44Logo.png`. `makeappx` accepts it, the package installs and the app
runs. The script indexes a folder that holds `Assets`, and fails if the index lacks the
manifest's name.

## The firewall

A full-trust app that listens beyond `127.0.0.1` triggers Windows' firewall prompt. The
manifest can [declare the rule instead](https://learn.microsoft.com/en-us/windows/apps/desktop/modernize/desktop-to-uwp-extensions):
`desktop2:FirewallRules`, one block per exe. Two things the first run showed:

- **`Profile="domainAndPrivate"` was not enough.** The VM's network was *Public* — what
  Windows 11 makes of a new network unless the user changes it. Windows prompted, and
  until someone answers it blocks. `Profile="all"` stopped it for the sidecar.
  Opening it everywhere is a decision: be able to say what is reachable. That app's API
  stays on `127.0.0.1`, and the one open port serves files only under addresses that
  carry a random token.
- **The main exe asked too**, although it serves nothing: a "pick a free port" crate
  tried the port on every interface. Asking `127.0.0.1:0` for a port does not: after that change a
  clean install added no rule of its own.

The rules Windows writes after a prompt stay when the package is removed, and come back
into force for the same package path. `install-test` clears them, or the next check reads
the last one's answer.

Microsoft's page does not say that the Store objects to these rules, nor that it
accepts them. Certification is the test.

## Where the data goes

- **Files that already exist under `%APPDATA%` are opened and changed in place.** So a
  user who moves from the direct download to the Store keeps their data, as long as the
  app's identifier (the folder's name) is unchanged. It also means both copies, if both
  are installed, write the same files.
- **New files go to the package's own folder**,
  [by Microsoft's description](https://learn.microsoft.com/en-us/windows/msix/desktop/desktop-to-uwp-behind-the-scenes)
  (`%LOCALAPPDATA%\Packages\<family>\LocalCache`), and are deleted when the app is
  uninstalled. Not checked here on a machine without the direct version.
- The install folder is read-only. An app that writes beside its exe fails.

## Start-up time

The first start after an install is the slow one: Defender reads the files, and an x64
exe on an ARM PC is translated. The sidecar took 20–30 s to answer, and about 40 s the
first time, where the app allowed 15 s — so it showed "could not start its server" over a
server that was starting. A tester would have seen the same dialog. If the app waits for a
sidecar, let it wait long while the process is alive, and fail at once when it exits.

An arm64 package removes the emulation. It needs arm64 builds of every sidecar, and both
packages go into the same submission.

## Installing without a certificate

Windows 11 installs an [unsigned package](https://learn.microsoft.com/en-us/windows/msix/package/unsigned-package)
whose Publisher carries a special OID, with `Add-AppxPackage -AllowUnsigned` from an
administrator PowerShell. `prlctl exec --current-user` is not elevated; the script has
SYSTEM create a scheduled task that runs as the signed-in user with the highest rights,
and deletes it afterwards. This is for testing: the test package never goes to the Store.

## What this does not prove

- **The Windows App Certification Kit** is not run: it is in the full SDK, not in the
  BuildTools package. Partner Center runs its own checks on upload.
- **Speed on a real x64 PC**, and Windows 10: the VM is Windows 11 on ARM.
- **The Store's own install**, which is signed. A package flight or a private audience
  shows that before the public does.
