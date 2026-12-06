# Round six ad kit (2026-12-05) · copy sheet

Why: LA fire-rebuild lane (marketing decision D21). Owners rebuilding after the January 2025 Palisades and Eaton fires need stamped, permit-ready drawings fast, and the City of Los Angeles, Malibu and LA County (for Altadena) each run their own rebuild rules. Every claim matches the fire rebuild landing page (`fire-rebuild.html`, website PR #30): 8 to 10 business days by size, counted from the day we start; no size percent (the City and County limits differ); no insurance or legal advice; no fixed fee; the deadline only as "if you need to show rebuild progress".

Format: F1 uses the ad C cadence (three photographed scenes with a slow push-in, big captions, an end card), muted, 17 s. F2 is a static, text-led card. Both in `4x5`, `9x16`, `1x1`. Stills: `images/home/ad-f-frame.jpg`, `ad-f-lot.jpg` (Gemini `gemini-3-pro-image-preview`, prompts in `docs/homepage-image-prompts.md`, round six), plus `ad-c-stamp.jpg`. The images show the rebuild ahead, never ruins or ash. Builders F1 and F2 in `scripts/build-ads.py`. AI disclosure on (`self_ai_disclosure` OPT_IN) for F1; F2 has no generated imagery.

Geo: zips 90272 (Pacific Palisades), 90265 (Malibu), 91001 (Altadena), location type home. Together they hold 15,907 of the 16,264 structures CAL FIRE's damage inspection (DINS) marks destroyed in the two fires (joined to 2020 Census ZIP code areas).

Landing: `https://www.velocitystud.io/fire-rebuild` with `utm_source=facebook&utm_medium=paid_social&utm_campaign=hv-zips&utm_content=<tag>`. CTA: Contact us.

## F1 · Planning your rebuild? (video)

- Primary text: Planning a home rebuild in the Palisades, Malibu or Altadena? We draw permit-ready plans in 8 to 10 business days from the day we start, by home size. We start once the documents your lot needs are in hand. Every set is stamped by a California licensed architect, with structural, MEP and Title 24 included. We check whether your parcel fits the like-for-like path before you pay anything, and the city or county makes the final call. Fees follow local market rates, and your free rundown gives the fee for your property.
- Headline: Permit-ready rebuild plans in days
- Description: Palisades, Malibu and Altadena
- Scenes: "Planning your rebuild?" · "Permit-ready plans in 8 to 10 business days." · "Stamped by a California licensed architect." · end card "We check your rebuild path first." with "We work in the Palisades, Malibu and Altadena. We check the like-for-like path for your parcel before you pay, and the city or county makes the final call. Business days count from the day we start, by home size. Fees follow local market rates." and the button "Get your permit path", `velocitystud.io/fire-rebuild`.
- Tag: `F1`

## F2 · Permit-ready rebuild drawings (static, text-led)

- Primary text: Planning a home rebuild in the Palisades, Malibu or Altadena? The City of Los Angeles, Malibu and LA County each run their own fire-rebuild rules. We check which one covers your lot before you pay anything, and the city or county makes the final call. We draw the whole permit-ready set, stamped by a California licensed architect. If you need to show rebuild progress by a certain date, put the date in the form, and we will tell you plainly whether we can meet it.
- Headline: We check your rebuild path first
- Description: Free rundown by email
- Card: "Palisades · Malibu · Altadena" · "Permit-ready rebuild drawings." · "Stamped by a California licensed architect." · "Structural, MEP and Title 24 in one set." · "We know the City and County rebuild paths." · "We check the like-for-like path for your parcel before you pay. Fees follow local market rates." · button "Get your permit path", `velocitystud.io/fire-rebuild`.
- Tag: `F2`

## Review

Fresh-context reviewer (Sonnet subagent, no shared context) on 2026-12-05, rubric: claims against `fire-rebuild.html`, no insurance or legal advice, tone for a grieving audience, Meta policy (personal attributes), voice.

- Pass 1 FAIL: the opener "Rebuilding after the Palisades or Eaton fire?" and the scene "Rebuilding after the fire?" imply the viewer's hardship under zip targeting (personal attributes); "We know the City and County rebuild paths" was repeated three times, read as working knowledge of all three places, and dropped the page's "the city or county makes the final call" hedge; the F1 fold cut "from the day we start" off the day count. Fixed: openers now "Planning a home rebuild in ...", scene "Planning your rebuild?", end card and F2 headline "We check your rebuild path first", the hedge added to both primary texts and the end card, the City and County line kept once on the F2 card (the page's own header, word for word), the day count and its qualifier moved before the fold, plus "We start once the documents your lot needs are in hand."
- Pass 2 PASS. Applied its non-blocking nits: the end card no longer opens with a verbless "Palisades, Malibu and Altadena.", and F2's opener matches F1's.
