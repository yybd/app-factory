# Partner Center, page by page

Read from the live site and Microsoft's documentation in December 2026. The pages are at
`…/dashboard/products/<StoreID>/submissions/<n>/` followed by `availability`,
`properties`, `ageratings`, `packages`, `options`. Opening them by address is steadier
than clicking rows: a banner that loads late moves the rows. Every page can be saved half
filled, so do the ones that wait for nobody first. After each save read the status on the
overview: a page saved with a fault says only "Incomplete" there, and the reason is on the
page itself.

| Page | What it wants | Watch for |
|---|---|---|
| Pricing and availability | markets (all, by default), visibility, schedule, **base price** | a free app still has to set a price of 0 — the page opens with "You must configure a price". The currency box filters by what is typed: type `USD` and pick the row |
| Properties | **category**, **privacy answer**, website and support contact, declarations, hardware | the support fields are shown to customers: no private address or phone. The declaration about purchases outside the Store's commerce applies to an app that sells by itself. **Two boxes come ticked**: backing up the app's data to OneDrive — untick it when the app keeps passwords or tokens there — and recording clips, which is for games. Once the package is in, the privacy answer turns to "Yes" and a policy URL is required |
| Age ratings | the IARC questionnaire; app type first ("All Other App Types" for most) | publisher name and email go to IARC. An existing IARC certificate ID can be given instead. A "Yes" opens follow-up questions, and the save needs a ticked agreement to IARC's terms: see below |
| Packages | the `.msix` | tick Windows 10/11 Desktop only. The upload is validated on the spot; a warning about `runFullTrust` is expected. **Upload it early**: the listing languages and the `runFullTrust` question appear only after it |
| Store listings | one per language | below |
| Submission options | publish after certification, by hand, or on a date | for a first release, "Don't publish until I select Publish now" leaves the moment to the owner |
| Additional Testing Information (left menu) | notes to the testers | how to test without special hardware, a test account if there is one, and why each restricted capability is needed |

**`runFullTrust`** is a restricted capability. A desktop app cannot be packaged without
it, and Submission options asks for a reason, in **at most 500 characters**: the app is an
existing Win32 desktop app packaged as MSIX, which executables run, and what they do.

## The age questionnaire

For an app that plays or shows content from the internet, "Online Content" is Yes, and the
questions about violence, sexuality, language and drugs are then about that content. Each
Yes there opens more: is it the app's focus, how strong, shown or only spoken. Propose all
of them, the follow-ups included, and let the owner decide: minor profanity and spoken drug
references gave a music and podcast app 3+ in Microsoft's and Europe's systems, Teen in the
US, 12+ in Germany and 18+ in Russia. The preview shows this before anything is saved.
Answer from the bottom of the page upward, because the follow-ups push the rest down. The
agreement to IARC's terms, with the statement of being an adult, is the owner's to give.

## The listing

**The text of the listing is not written here.** `store-metadata-writer` (shared-track)
writes it into `<slug>/store/microsoft/<locale>/` — `description.txt`,
`short_description.txt`, `features.txt`, `keywords.txt`, `release_notes.txt` — to the
rules in its `microsoft.md` reference: what each field is for, what search reads, and
what certification refuses. That file is the authority; the table below is a copy for
filling the form, and when the two differ the table is the one to fix.

Limits from [Microsoft's page](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/add-and-edit-store-listing-info):

| Field | Limit |
|---|---|
| Description (required) | 10,000 characters, plain text |
| Short description | 1,000; only the first 270 show in some places |
| What's new | 1,500; empty for a first submission |
| Product features | 20, of 200 characters each |
| Short title | 50 |
| System requirements | 11 items of 200 characters |
| Keywords | 7, of 40 characters each, and 21 words in all |

With no hub, the nearest source is the Play description: read it for lines that are true
only on a phone and for features the Store build leaves out, move its feature list into
the Product features field instead of repeating it, and state the product's important
limits (policy 10.1.1). The name holds no descriptive text.

[Images](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/screenshots-and-images):
at least one screenshot and up to ten, PNG, **1366×768 or larger**; Microsoft suggests
four or more. They must show the Windows app, not the phone or Mac one. A 300×300 tile
icon is recommended.

**Many languages: the text by CSV, the pictures page by page.** This is what worked for 13
languages:

1. **Export listings** downloads a CSV: a row per field, a column per language the package
   declares. Fill `Description` (from `description.txt`), `ShortDescription` (`short_description.txt`),
   `Feature1…` (`features.txt`, a line each), `SearchTerm1…` (`keywords.txt`, a line each),
   `ReleaseNotes` (`release_notes.txt`) and `CopyrightTrademarkInformation`; keep UTF-8 with a BOM. **Import listings** → Upload .csv
   takes it back, and the browser tool can do that. It took under a minute.
2. On each language's page, put the screenshots into the desktop file input **one at a
   time**, some six seconds apart: given several at once it takes only the first. All six,
   the box art and Save fit in one batch of browser calls, about a minute and a half per
   language. The Save button's reference changes between languages; look it up on each.
3. Export again and compare with what was meant: text equal, six different pictures each.

**The folder import did not work.** It takes the CSV and the pictures together (paths start
with the folder's own name, `my_folder/en-us/01.png`; the user has to pick the folder). With
78 screenshots it stalled at "Importing", and the whole site then answered **"Access
Denied"** from its delivery network for between five and fifteen minutes. The burst of
uploads is the likely cause, not a proven one. If it happens, stop and wait: the draft is on
the server, and reloading only adds requests.

### Screenshots of the Windows app

Take them in the VM, from a copy of the app under another identifier, so it has a data
folder of its own and the user's data never shows. Start it with
`WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS="--remote-debugging-port=9333 --lang=en-US"`: the
page can then be driven over the DevTools protocol from PowerShell, clicking the app's own
controls by their text. Place the window with `SetWindowPos`, photograph with
`prlctl capture`, and crop to the window's `DwmGetWindowAttribute` bounds. `prlctl exec`
fails now and then with `PrlJob_GetResult: Invalid argument`; run it again. Delete the copy,
its data and any firewall rule it left when done.

## Certification

Security, technical and content checks,
[up to three business days](https://docs.microsoft.com/en-us/windows/uwp/publish/msiexe/the-app-certification-process).
A failure comes with a report. Partner Center itself says "usually a few hours".

**Submit for certification** sends at once: there is no summary and no second question, so
everything has to be shown to the owner before the click. The button spins for up to half a
minute; do not press it twice. The page then shows Submission → Pre-processing →
Certification → Publishing, a **Cancel certification** button, and, when the release is
held, "Your product will start publishing when you click on Publish now".

## The API and the `msstore` command

`brew install microsoft/msstore-cli/msstore-cli` runs on a Mac.
`msstore publish --inputFile <file.msix> --appId <StoreID> --noCommit` uploads and leaves
a draft. It is not for the first time:
[the API requires](https://learn.microsoft.com/en-us/windows/uwp/monetize/create-and-manage-submissions-using-windows-store-services)
one submission already made in Partner Center, age ratings answered. It also needs an
Entra (Azure AD) directory and an app registration with the Manager role, which the owner
creates; its tenant, client and seller IDs and its secret are credentials and stay out of
the repo. A submission made through the API and then edited in Partner Center can no longer
be changed through the API. None of this has been run from this skill yet.
