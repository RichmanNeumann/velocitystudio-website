# Round four ad kit (2026-12-02) · copy sheet

> Timeline update, 2026-12-06 (Richman): delivery is "from 5 business days" (ready to submit from 5 business days after we start), never a fixed range or a fixed number, because several projects take more than 10 days. The timeline lines below now say "from N business days". Any ad already live with the old wording needs the same change in Ads Manager, and any rendered image or video that shows the old wording needs a re-render.

Why: every signed homeowner contract through Dec 2 is in a California zip with a typical home value of $1.39M or more, and fees now follow local market rates (sales decision D33). Round four aims at owners in those zips with projects that can start at signing (garage and interior conversions, basement suites, remodels), and replaces every live ad that stated a fixed fee.

Format: the ad C cadence (three photographed scenes with a slow push-in, big captions, an end card), muted, 16.5 s, in `4x5`, `9x16`, `1x1`. No dollar figure on screen; the description says fees follow local market rates. Stills: `images/home/ad-g-*.jpg`, `ad-h-*.jpg`, `ad-r-*.jpg` (Gemini `gemini-3-pro-image-preview`, prompts in `docs/homepage-image-prompts.md`), plus `ad-c-stamp.jpg`. Builders G, H, R in `scripts/build-ads.py`.

Landing: `https://www.velocitystud.io/` with UTMs in the creative's URL parameters: `utm_source=facebook&utm_medium=paid_social&utm_campaign=<campaign tag>&utm_content=<ad tag>`. CTA: Learn more.

## C2 · Whole house, corrected description (video, the ad C videos unchanged)

- Primary text: Waiting months on drawings is common. It should not be. Velocity Studio draws, engineers and stamps your permit set from 5 business days after we start: ADUs, remodels and new homes up to 4,000 sq ft across California. Fixed fee, confirmed in writing before you pay.
- Headline: Permit-ready in days, not months
- Description: Stamped permit sets for ADUs, conversions, remodels and new homes across California. Fees follow local market rates.
- Tag: `C2`

## G · Your garage is already built (video)

- Primary text: Your garage already has walls, a roof and a foundation. We draw the plans to turn it into an ADU, with structural, MEP and Title 24, stamped by a California licensed architect and permit-ready from 5 business days after we start. Room for family or guests. Enter your address for a free rundown with the exact fee.
- Headline: Garage to ADU, permit-ready from 5 days
- Description: Fees follow local market rates.
- Scenes: "Your garage is already built." · "Permit-ready ADU plans from 5 business days." · "Stamped by a California licensed architect." · end card "No new foundation to pour." with "We tell you in our first email if your lot needs a survey or soils report. Business days count from the day we start. Fees follow local market rates. Your free rundown gives the exact fee for your address."
- Tag: `G`

## H · Room for family, interior ADU (video)

- Primary text: Want family close, but not in the guest room? An ADU inside your existing walls uses space you already have. We deliver the stamped permit set from 5 business days after we start, with structural, MEP and Title 24 included. Enter your address for a free rundown with the exact fee.
- Headline: Room for family, inside your walls
- Description: Fees follow local market rates.
- Scenes: "Room for family." · "Inside the walls you already have." · "Permit-ready from 5 business days." · end card "An interior ADU, permit-ready." with "Conversions inside your existing walls across California. Structural, MEP and Title 24 included. Business days count from the day we start. Fees follow local market rates. Your free rundown gives the exact fee for your address."
- Tag: `H`

## R · Walls coming out? (video)

- Primary text: Kitchen, bath, or a wall coming out? Slow rounds of drawings hold up your build. We draw, engineer and stamp your remodel plans from 7 business days after we start. Enter your address for a free rundown with the exact fee.
- Headline: Remodel plans from 7 business days
- Description: Fees follow local market rates.
- Scenes: "Walls coming out?" · "Stamped remodel plans from 7 business days." · "Structural, MEP and Title 24 included." · end card "Tired of waiting on remodel drawings?" with "Kitchens, baths and moved walls across California, drawn, engineered and stamped by one team. Business days count from the day we start. Fees follow local market rates. Your free rundown gives the exact fee for your address."
- Tag: `R`

## Review

Fresh-context reviewer (Sonnet) on 2026-12-02 failed the first draft: "permitted" overstated (city review is separate), day counts must say they start after we start, "usually need no survey or soils report" and "start soon after you sign" were unsupported, "basement suite" and "junior ADU" are not on the website, "tenant" invited a housing-category question, and the R primary text assumed the viewer had a designer. All fixed above. The C2 videos are the ad C videos unchanged; their end card still reads "Months to a permit is normal. It should not be."

## In Ads Manager

Filled in at launch: campaign, ad set, creative and ad IDs, below.
