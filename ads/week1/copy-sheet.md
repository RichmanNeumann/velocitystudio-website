# Week-one ad kit · copy sheet

> Timeline update, 2026-12-06 (Richman): delivery is "from 5 business days" (ready to submit from 5 business days after we start), never a fixed range or a fixed number, because several projects take more than 10 days. The timeline lines below now say "from N business days". Any ad already live with the old wording needs the same change in Ads Manager, and any rendered image or video that shows the old wording needs a re-render.

Pricing note (2026-12-02): fees now follow local market rates (sales decision D33), so every price below is a range or a "from" price that matches the website. The ads that ran with the old fixed fees (I1-adu, V1) were paused on 2026-12-02 and replaced in round four (`ads/round4/copy-sheet.md`).

Files in this folder: `V1-*.mp4`, `V2-*.mp4`, `I1-adu-*.jpg`, `I1-house-*.jpg`, `I2-*.jpg`, each in `4x5` (1080x1350, feed), `9x16` (1080x1920, Reels and Stories), `1x1` (1080x1080). Videos are H.264, muted, captions burned in; V1 is 13 s, V2 is 12.5 s.

## Campaign setup (same for all four)

- Objective: Leads, with the website conversion event set to the custom "high tier" lead event once CAPI is confirmed; until then optimize for Lead.
- Location: California. Age 35 to 65. Detailed targeting: accessory dwelling unit, garage conversion, home improvement, home construction, construction loan, real estate investing. Advantage+ audience on, with those as suggestions.
- Placements: Advantage+ placements. Upload all three ratios per ad and let Meta pick.
- Budget: one campaign, four ad sets (one per concept) or one ad set with four ads; for a first week, one ad set with four ads at a flat daily budget gives cleaner comparison.
- CTA button: Learn more (Meta's closest to "See if you qualify").
- Landing URL pattern: `https://velocitystud.io/?utm_source=meta&utm_medium=paid&utm_campaign=fasttrack-w1&utm_content=<AD-ID>` where AD-ID is V1, V2, I1-adu, I1-house, or I2.

---

## V1 · Days, not months (video, control)

- Primary text: Waiting months for drawings? We deliver full permit sets for ADUs and homes under 3,000 sq ft from 5 business days, priced by size from $6,000 and stamped by a California licensed architect. Two minutes to see if your lot qualifies.
- Headline: Permit plans in days, not months.
- Description: ADUs from $6,000. Homes from $12,800. Fees follow local market rates.
- URL: https://velocitystud.io/?utm_source=meta&utm_medium=paid&utm_campaign=fasttrack-w1&utm_content=V1
- On-screen beats: 0-1.5 s hero grid scroll, "Permit-ready from 5 days." · 1.5-3.5 s "Waiting months for drawings?" · 3.5-6.5 s live-session clip, the solution line · 6.5-8.5 s price spectrum, "From $6,000." · 8.5-10.5 s sheet stack, "Every sheet the city asks for." · 10.5-13 s CTA.

## V2 · Still waiting on your drafter? (video, pain hook)

- Primary text: If your architect takes days to reply and weeks per round of drawings, you are paying for their other projects. We put one production architect on yours and deliver a stamped, permit-ready set from 5 business days. ADUs from $6,000.
- Headline: Your plans, on the date we promised.
- Description: One architect on your project, and only yours.
- URL: https://velocitystud.io/?utm_source=meta&utm_medium=paid&utm_campaign=fasttrack-w1&utm_content=V2
- On-screen beats: 0-1.5 s pain clip, no text · 1.5-3.5 s "Still waiting on your drafter?" · 3.5-5.5 s "Days for a reply. Weeks per round. Months for a permit." · 5.5-8.5 s live-session clip, "One architect on your project, and only yours. Full permit sets from 5 business days." · 8.5-10.3 s "From 5 days for an ADU. From 10 for a house." · 10.3-12.5 s CTA.

## I1-adu · Price-and-days ladder, ADU end (image)

- Primary text: Getting quotes that take a meeting to produce? Full permit sets for ADUs and homes under 3,000 sq ft, from 5 business days. Fixed fee by size and location, days by size, stamped by a California licensed architect with structural, MEP, and Title 24 included.
- Headline: Fixed fee for your property, from $6K.
- Description: Small ADU: from 5 business days, $6,000 to $8,100.
- URL: https://velocitystud.io/?utm_source=meta&utm_medium=paid&utm_campaign=fasttrack-w1&utm_content=I1-adu

## I1-house · Price-and-days ladder, house end (image)

- Primary text: same as I1-adu.
- Headline: Fixed fee for your property, from $6K.
- Description: Large home: from 10 business days, $17,000 to $26,900.
- URL: https://velocitystud.io/?utm_source=meta&utm_medium=paid&utm_campaign=fasttrack-w1&utm_content=I1-house

## I2 · 60 days versus 5 (image)

- Primary text: State law gives the city 60 days to review an ADU. Most drafters take longer than that just to hand you the set. We deliver a stamped, permit-ready set from 5 business days and answer every plan check comment within 3 business days until the permit issues.
- Headline: Permit-ready from 5 business days.
- Description: Stamped by a California licensed architect.
- URL: https://velocitystud.io/?utm_source=meta&utm_medium=paid&utm_campaign=fasttrack-w1&utm_content=I2

---

## Reading results after a week

- Judge on qualified leads (form passes, tier high in Pipedrive) per dollar, not clicks or raw submits.
- The page records utm_content on every lead, so each concept's passes are visible in Pipedrive without Meta's attribution.
- Kill anything with no pass after roughly 3x the cost of the best ad's first pass; double the winner's budget and add V3 (Richman on camera) when it is recorded.

## Rebuilding

`python scripts/build-ads.py` rebuilds everything from the site assets; `python scripts/build-ads.py V2` rebuilds one concept. Copy changes live in that script.

## In Ads Manager (built 2026-10-21 through the Meta Ads MCP, all paused)

- Campaign `120248961380990532` "Fast-track homeowners · week 1 (fasttrack-w1)": Leads objective, campaign budget $100/day, highest volume, no special ad category.
- Ad set `120248961390240532` "California homeowners 35-65 · website Lead": optimizes for the pixel Lead event (pixel 778078978037243), website destination, California only, Advantage+ audience with 35 to 65 as the suggestion (hard floor 25), Advantage+ placements, 7-day click / 1-day view attribution. No interest targeting; Meta's API needs verified interest IDs and the copy-sheet interests are left for Ads Manager if wanted.
- Ads: V1 `120248961403990532`, V2 `120248961406930532`, I1-adu `120248961404720532`, I2 `120248961405380532`. Each is one creative with placement asset customization: 4:5 fallback, 9:16 for Stories and Reels, 1:1 for Marketplace, right column and Explore.
- AI disclosure was not declared (field omitted). I1-house is uploaded to the media library but has no ad.

- Launched 2026-10-21 about 12:30 PT through the connector: campaign, ad set and all four ads ACTIVE, ads in Meta review. Location targeting is Meta's current default (living in or recently in California); editing the ad set's locations in Ads Manager trips error 1870194, so make targeting edits through the connector.

## Round three (built 2026-11-04 through the connector, all ACTIVE, in review)

Concepts and the read of Video 3 that led to them: `ads/round3-proposals.md`. Media in `ads/round3/`, builders C, D, E in `scripts/build-ads.py`, stills from the prompt blocks `ad-c-*.jpg`, `ad-d-duplex-site.jpg`, `ad-e-builder.jpg` in `docs/homepage-image-prompts.md`.

- Video 3b · corrected copy: creative `1619125516367863`, ad `120249197270160532` in the TOFU ad set `120247854074950532` (campaign `120247045831660532`, $100/day). Same video `1919477256140219`, body now says "5 to 10 business days" and "one contract", not "3 days". URL `...utm_campaign=tofu&utm_content=V3b`. The original Video 3 `120247854092580532` is still running; pause it once 3b has a day of spend.
- Test campaign `120249078741190532` renamed "Fast-track · round 3 test, ads C, D and E (fasttrack-r3)", $60/day, ad set `120249078746110532` (pixel Lead, California). A-test and B-test paused.
- C · Whole house (video, PAC): videos 4x5 `2307676589966118`, 9x16 `1816304913015382`, 1x1 `3717795485034856`; creative `2634490150346260`; ad `120249197317750532`. CTA Learn More, `utm_content=C`.
- D · Carry (image, PAC): hashes 4x5 `e007d02735021e3182b17b207c4b641c`, 9x16 `6c3cc2ea73ca4a810ca70d9d47bfcce1`, 1x1 `f0dcda382ae5148e703e4068c603c361`; creative `1401459781758777`; ad `120249197314680532`. CTA Get Quote, `utm_content=D`.
- E · Repeat sets (image, PAC): hashes 4x5 `2fe74bb219a915bd9016ae087b1119de`, 9x16 `d2feb3fb0b6cb3b860b292e0ad88050a`, 1x1 `1d9a2d23b8b8b9de7ed4b813ff530716`; creative `2244455449444958`; ad `120249197315140532`. CTA Contact Us, `utm_content=E`.
- Reading results: the site records utm_content and, since Nov 4, the persona answer on every lead. Judge C against Video 3b on cost per ready-now lead; judge D and E on builder/developer personas and new-home or duplex leads, not on lead count.
