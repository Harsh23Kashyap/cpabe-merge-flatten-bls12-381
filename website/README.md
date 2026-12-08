# website

Static Vite site for this study. `npm ci`, then `npm run build` (projects results/extension into public/data.json and writes dist/), `npm run check` (compares the projected data back to the raw rows), `npm run preview` (127.0.0.1 only). `SITE_BASE` sets the base path (default `./`). `python3 tools/check_export.py <export.json>` checks a tree export from the page against the bundled data. UI-SPEC.md records the design and UNSLOP_REVIEW.md the review fixes.
