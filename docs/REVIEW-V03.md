# Portfolio v0.3 review

The approved homepage remains the visual baseline. The personal archive now has five separate exhibits and the project gallery has three separate case studies, each bilingual. The gaming timeline stays in the gaming exhibit. No contact form, tracking, external scripts or private project code.

## Test strategy
- Python smoke tests for the 26 documents, local paths and the required WebP.
- Playwright browser checks for Chromium, Firefox and WebKit, at 1440, 768, 390 and 320 px widths. This is a smoke suite, not a WCAG certification.
- Browser screenshots generated as a separate CI artifact.
- The original main branch and deployed site remain unchanged.
- The optional full-body portrait and authentic project screenshots are not included yet.

## Release gates
Inspect actual browser screenshots, check full keyboard and screen-reader experience, validate links to external services, audit old Git history and all image rights, and review the public deployment file allowlist. Do not copy the legacy site or its contact information to the release. Do not deploy before review.
