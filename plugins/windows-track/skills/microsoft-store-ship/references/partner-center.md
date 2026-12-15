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

Play's full description (4,000) fits as it is. Read it for lines that are true only on a
phone, and for features the Store build leaves out.

[Images](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/screenshots-and-images):
at least one screenshot and up to ten, PNG, **1366×768 or larger**; Microsoft suggests
four or more. They must show the Windows app, not the phone or Mac one. A 300×300 tile
icon is recommended.

**Many languages: one folder, imported once.** On a listing's own page the browser tool
gets one picture in per call, and 13 languages of six are 78. Instead:

1. **Export listings** downloads a CSV: a row per field, a column per language the package
   declares. Fill `Description`, `ShortDescription`, `Feature1…`, `SearchTerm1…`,
   `CopyrightTrademarkInformation`, `DesktopScreenshot1…`. Keep UTF-8 with a BOM.
2. Put it in a folder with the pictures. A picture's path starts with the folder's own
   name, with forward slashes: `my_folder/en-us/01.png`. One CSV in the folder.
3. **Import listings** → Upload folder. The browser tool cannot pick a folder: the user
   does. A CSV with text only goes through the tool, under Upload .csv.

A text CSV for 13 languages went in within a minute. A folder with 78 screenshots stalled at
"Importing", and the whole site then answered **"Access Denied"** from its delivery network,
for more than five minutes. The likely cause is the burst of uploads; that is not proven.
When it happens, stop and wait: the saved draft is on the server, and reloading only adds
requests. Import the text first, so that only pictures are left to repeat.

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
A failure comes with a report.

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
