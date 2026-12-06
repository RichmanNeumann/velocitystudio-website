# Round five ad kit (2026-12-03) · copy sheet

> Timeline update, 2026-12-06 (Richman): delivery is "from 5 business days" (ready to submit from 5 business days after we start), never a fixed range or a fixed number, because several projects take more than 10 days. The timeline lines below now say "from N business days". Any ad already live with the old wording needs the same change in Ads Manager, and any rendered image or video that shows the old wording needs a re-render.

Why: Richman wants projects that are unblocked to submit. Owners whose permit stalled with an earlier designer, or who already paid for a survey, soils report or plans, usually hold the documents that otherwise take weeks to get. Minimum project size is a full ADU, so the copy speaks to ADUs, additions and new homes only.

Format: the ad C cadence (three photographed scenes with a slow push-in, big captions, an end card), muted, 16.5 s, in `4x5`, `9x16`, `1x1`. No dollar figure. Stills: `images/home/ad-s-stalled.jpg`, `ad-s-redraw.jpg`, `ad-s2-docs.jpg` (Gemini `gemini-3-pro-image-preview`, prompts in `docs/homepage-image-prompts.md`, round five), plus `ad-c-stamp.jpg`. Builders S and S2 in `scripts/build-ads.py`. AI disclosure on (`self_ai_disclosure` OPT_IN).

Landing: `https://www.velocitystud.io/` with `utm_source=facebook&utm_medium=paid_social&utm_campaign=hv-zips&utm_content=<tag>`. CTA: Learn more.

## S · Permit stalled? (video)

No speed claim: no turnaround for stalled-permit redraws is approved (coordinator, 2026-12-03). Wording matches the live #stalled section.

- Primary text: Is a permit stuck in plan check, or a set that never got finished? Send us your plans, the city's comments and the survey and reports you already have. We redraw the set and answer the comments so it is ready to resubmit. ADUs, large additions and new homes across California. Every set is stamped by a California licensed architect. Enter your address for a free rundown with the fee.
- Headline: Permit stalled? Send us your plans.
- Description: Fees follow local market rates.
- Scenes: "Permit stalled?" · "We redraw it and answer the comments." · "Redrawn and ready to resubmit." · end card "Existing surveys and reports can help." with "Send your plans, the city's comments and the survey and reports you already have. In our first email we tell you which documents your project needs. ADUs, large additions and new homes across California. Fees follow local market rates. Your free rundown gives the fee for your address."
- Tag: `S`

## S2 · A survey on hand (video)

- Primary text: Some lots need a survey or soils report before drawings can start, and drawing the full set before they arrive can mean drawing twice. If you already have yours, or plans from an earlier designer, send them with your first reply. We check which documents your ADU, large addition or new home needs and ask local firms for quotes on anything missing. Once the documents your lot needs are in hand, we start, and you get the stamped set ready to submit from 5 business days later. Larger projects take longer. Business days count from the day we start. Enter your address for a free rundown with the fee for your property.
- Headline: A survey on hand can mean an earlier start.
- Description: Fees follow local market rates.
- Scenes: "A survey on hand?" · "Then work can start sooner." · "Ready to submit from 5 business days after we start." · end card "Bring what you already have." with "Survey, soils report, arborist report or plans from an earlier designer. In our first email we check what your project needs and ask local firms for quotes on anything missing. ADUs, large additions and new homes across California. Business days count from the day we start. Fees follow local market rates. Your free rundown gives the fee for your address."
- Tag: `S2`

## S3 · Stalled permit, 3 to 5 day pickup (video, the S videos unchanged)

Richman approved on 2026-12-03: stalled permits vary, but we can usually pick up the open round of plan check comments in 3 to 5 days, then drive the permit to the finish line. S3 replaces S (paused once S3 is live).

- Primary text: Permit stuck in plan check? Stalled permits vary in how complete they are, but we can usually pick up the open round of plan check comments in 3 to 5 days, and then drive the permit to the finish line from there. Send us your plans, the city's comments and the survey and reports you already have. ADUs, large additions and new homes across California. Every set is stamped by a California licensed architect. Enter your address for a free rundown with the fee.
- Headline: Stalled permit? We usually pick up comments in 3 to 5 days.
- Description: Stalled permits vary. Fees follow local market rates.
- Tag: `S3` · ad 120249667357520532 · creative 1474612507375396 · AI label on.
- Review: fresh-context Sonnet (`claude -p`) failed the first draft for "answer the open round" (stronger than the approved "pick up") and "see the permit through to the end" (vaguer than "drive the permit to the finish line"). Fixed; the same fixes went into website PR #27.

## S4 · Stalled permit, 3 to 5 business day pickup (video, the S videos unchanged)

Richman confirmed on 2026-12-04 that the pickup means business days. S4 replaces S3 (Richman 2026-12-04): same copy as S3, with "3 to 5 business days" in the primary text and headline. The website says the same (index.html #stalled and the FAQ).

- Primary text: Permit stuck in plan check? Stalled permits vary in how complete they are, but we can usually pick up the open round of plan check comments in 3 to 5 business days, and then drive the permit to the finish line from there. Send us your plans, the city's comments and the survey and reports you already have. ADUs, large additions and new homes across California. Every set is stamped by a California licensed architect. Enter your address for a free rundown with the fee.
- Headline: Stalled permit? We usually pick up comments in 3 to 5 business days.
- Headline length: 68 characters, over the 40 Meta recommends; Meta accepts it but may truncate it in some placements.
- Description: Stalled permits vary. Fees follow local market rates.
- Tag: `S4` · not built yet (ad and creative ids go here once it is live; pause S3 then).

## Review

Fresh-context reviewer (Sonnet, `claude -p`, no tools) on 2026-12-03 failed the first draft: S carried speed language ("let's get it moving", a day-count line, "the timing"), "stamped and ready to resubmit" read as a guarantee, "we build on them where they still apply" was unsupported, S2 said surveys "take weeks" and "often" hold up drawings (unsupported), the S2 day count lacked the "once the documents are in hand" condition, "additions" could invite small jobs (now "large additions"), and "Already have your survey?" read as a personal-attribute question. All fixed above. Second pass (2026-12-03): the no-speed rule for S, policy and minimum-size checks passed; it asked for the S2 day count to carry "by project size" and the start-date line in the primary text, "the fee for your address" instead of "the exact fee", and "the full set" in the drawing-twice line. Applied. Launched after the second pass.
