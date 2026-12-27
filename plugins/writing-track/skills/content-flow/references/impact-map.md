# The impact map — which texts a change touches

Read the diff between the commit a text was derived from and the code now. Class each
change; one release is usually several classes, and the stages are the union.

## How to tell each class from the code

| Class | What the diff shows |
|---|---|
| **A feature added or removed** | a new screen, command, menu item, setting or export format; a view or handler deleted; a feature flag turned on for everyone |
| **A new platform** | a new target, a new build configuration, a platform folder that did not exist, a manifest for another store. Compare what the code builds with the profile's platform list — every time |
| **A new language** | a new locale in the string catalog, a new `values-<lang>` folder, a new dictionary file |
| **The name** | the display name, the bundle's product name, the launcher label |
| **A price** | a product or price identifier, a tier, a trial length, what a purchase unlocks; `prices.json` in the hub |
| **A permission, library or server** | a usage-description key, a manifest permission, an entitlement, a dependency added or removed, a new hostname |
| **A bug fix** | behaviour corrected to what the texts already say. If the texts described the bug as a limit, it is a feature change |
| **A design change** | layout, colours, icons, typography — what a screenshot would show differently, with no change in what the app does |

A diff that fits none of these is put in front of the owner. Do not class it as a bug fix
to avoid the work.

## What each class touches

| Class | README | Profile | In-app strings | Page and translations | Privacy | Media | Stores | Site |
|---|---|---|---|---|---|---|---|---|
| A feature added or removed | ✓ | ✓ | if it has words | ✓ | if it touches data | if it shows on screen | ✓ | ✓ |
| A new platform | ✓ | ✓ | ✓ for that platform | ✓ | ✓ | ✓ | ✓ a new listing | ✓ |
| A new language | — | ✓ | ✓ | a new translation | — | if the screen is translated | ✓ | ✓ |
| The name | ✓ | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| A price | — | ✓ | if the app shows it | — the page points at the price record | — | if a caption shows it | ✓ | ✓ through `price-sync` |
| A permission, library or server | — | if it changes the privacy stance | the permission prompt | if mentioned | ✓ | — | the privacy label | ✓ the policy page |
| A bug fix | — | — | — | — | — | — | release notes | — |
| A design change | — | — | — | — | — | ✓ | screenshots | screenshots |

## What runs whatever the class

- The review check on every text that changed.
- `copy-audit` across every surface.
- Release notes, for a release that ships: they are a store text, written by
  `store-metadata-writer` from what the owner says changed (the README's newest
  version-history entry is the raw material), and are a *small update* for review.

## A new platform is a first release on that route

The texts above are updated; the route itself — a listing that does not exist yet, media
at that store's sizes, credentials, a first submission — is a first release on that
route. The App Store, Google Play and direct download belong to `launch-app`, which
carries a route of its own beside the ones already live; the Microsoft Store belongs to
`microsoft-store-ship` (windows-track). This skill says so in its plan and does not treat
the new route as an update.
