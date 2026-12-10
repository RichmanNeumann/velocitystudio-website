# Meta Conversions API events from Pipedrive

`api/pd-meta-webhook.js` turns Pipedrive deal and person changes into Meta CAPI events. The event table is in the file header. This note records the rules that keep the Purchase signal honest.

## A $0 Purchase is held, not sent

A won deal with value 0 or no value does not send Purchase. A $0 Purchase tells Meta that a conversion happened and was worth nothing, which pulls ROAS down and teaches the ad system to find more low-value buyers. In December 2026 six duplicate "website lead" deals (1338, 1274, 1132, 1110, 1133, 442) were closed as won at $0 and each sent a $0 Purchase.

When a later update changes a won deal's value to more than 0, and Purchase is not yet in the deal's `meta_event_sent` field, the webhook sends Purchase then. So entering the value after marking the deal won still works.

## Close duplicate deals as lost or merge them, never as won

A duplicate deal is not a sale. Merge it into the real deal, or close it as lost. Marking a duplicate as won records a sale that did not happen; if it ever gets a value, it sends a Purchase to Meta.

## Event identity and timing

- Every event has a fixed `event_id` per event and deal, for example `purchase-1338` or `termsagreed-1338` (`leadqualityscored-<personId>-<score>` for the person event). Meta drops repeats with the same `event_id`, so Pipedrive retries and near-simultaneous webhooks count once.
- Purchase uses the deal's `won_time` as `event_time`. TermsAgreed uses the deal's `stage_change_time`. Either falls back to the current time when it is missing or more than about 7 days old, because Meta rejects older events.
- When one update moves a deal into Terms Agreed (stage 10) and marks it won, TermsAgreed is sent first, then Purchase.
- A Meta failure returns 502, so Pipedrive retries. Events already recorded in `meta_event_sent` are skipped on the retry.

## Tests

`node --test tests/pd-meta-webhook.test.js` runs offline; it fakes the Pipedrive and Meta HTTP calls.
