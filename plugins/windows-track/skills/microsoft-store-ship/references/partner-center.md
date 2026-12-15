# Partner Center, page by page

Read from the live site and Microsoft's documentation in December 2026. The pages are at
`…/dashboard/products/<StoreID>/submissions/<n>/` followed by `availability`,
`properties`, `ageratings`, `packages`, `options`. Opening them by address is steadier
than clicking rows: a banner that loads late moves the rows. The listing page itself was
not opened; what is said about it comes from the documentation.

| Page | What it wants | Watch for |
|---|---|---|
| Pricing and availability | markets (all, by default), visibility, schedule, **base price** | a free app still has to choose Free — the page opens with "You must configure a price" |
| Properties | **category**, **privacy answer**, website and support contact, declarations, hardware | the support fields are shown to customers: no private address or phone. The declaration about purchases outside the Store's commerce applies to an app that sells by itself |
| Age ratings | the IARC questionnaire; app type first ("All Other App Types" for most) | publisher name and email go to IARC. An existing IARC certificate ID can be given instead |
| Packages | the `.msix` | tick Windows 10/11 Desktop only. The upload is validated on the spot |
| Store listings | one per language | below |
| Submission options | publish after certification, by hand, or on a date | for a first release, "Don't publish until I select Publish now" leaves the moment to the owner |
| Additional Testing Information (left menu) | notes to the testers | how to test without special hardware, a test account if there is one, and why each restricted capability is needed |

**`runFullTrust`** is a restricted capability. A desktop app cannot be packaged without
it, and the submission asks for a reason. One sentence is enough: the app is an existing
Win32 desktop app packaged as MSIX, and what it does that needs it.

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

Play's full description (4,000) fits as it is. Read it for lines that are true only on a
phone, and for features the Store build leaves out.

[Images](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/screenshots-and-images):
at least one screenshot and up to ten, PNG, **1366×768 or larger**; Microsoft suggests
four or more. They must show the Windows app, not the phone or Mac one. A 300×300 tile
icon is recommended.

With many languages, use **Export listings** and **Import listings** on the submission page
rather than filling each by hand.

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
