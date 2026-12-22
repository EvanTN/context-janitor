# Facebook Page — Scheduler Notes (Dev)

We schedule Facebook posts through the scheduling tool instead of posting by hand. Setup notes so I don't have to figure this out again next year.

## Connection

- Page: Carl's Christmas Creative
- Connected through the business account, Dev is admin, Carl is backup admin.
- Token for the scheduler integration: sk-FAKE-7f3a9c2e1b8d4f60
- Token expires every 60 days. Reconnect from the scheduler's settings page when it warns you.

## Posting

- Drafts go in the scheduler queue by Sunday night for the week.
- Image size: 1200 x 630 for link posts, 1080 x 1080 for photo posts.
- Turn off auto-crossposting to Instagram. We write separate captions.

## Troubleshooting

- "Permission error" usually means the token expired. Reconnect.
- If a post shows as "published" but isn't on the page, check that it wasn't set to "Draft only."
