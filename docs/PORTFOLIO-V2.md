# Portfolio v2 — Human & Code

## Goal
Evolve the original classroom website into an accessible, bilingual professional portfolio while retaining its distinctive human/cyborg navigation. Main and the published site remain untouched until review.

## Design direction
- Cinematic split portrait on the homepage, with two real navigation links and equivalent keyboard/touch interactions.
- Human: warm analog editorial storytelling, original retro objects, travel and creative interests.
- Code: restrained technological editorial design, professional experience, selected projects and engineering evidence.
- Avoid generic AI aesthetics, excessive glow, decorative cards, meaningless animation and invented credentials.

## Architecture proposal
Evaluate Astro + TypeScript with static output for GitHub Pages; use CSS and native browser APIs first, and add animation dependencies only when justified. Preserve legacy URLs or provide static redirects. Spanish and English content, local assets, responsive images and reduced-motion support.

## Privacy and security
- Do not copy existing email addresses, private contact details, secrets, employer code, private repository links or internal infrastructure into new content.
- Prefer public GitHub and LinkedIn links; no contact form until a suitable privacy-preserving mechanism is approved.
- Audit tracked files, Git history, asset metadata and licenses before release. Never rewrite public history or delete original assets without approval.
- Review third-party packages and skills as untrusted code; pin dependencies and avoid unnecessary third-party requests.

## Initial audit
Five HTML pages, one CSS stylesheet and an unused JavaScript file. Existing split portrait uses links. CSS has no media queries. Spanish pages declare English. Contact uses mailto and requests unnecessary information. External fonts/icons and large images need review. Some malformed HTML and CSS declarations are present.

## Acceptance criteria
- Fully usable with keyboard, touch and without JavaScript for core navigation.
- Responsive layouts, visible focus, meaningful labels, no color-only distinctions, reduced motion.
- Validate HTML, links, builds, accessibility and performance; test Chromium, Firefox and WebKit.
- No sensitive data in generated static output or committed new files.
- Verify public claims, translations, project screenshots and asset rights before publishing.

## Milestones
1. Audit repository history, assets and candidate design tools.
2. Define visual system and bilingual content.
3. Build isolated prototype and review it.
4. Implement and test full portfolio.
5. Publish only after review.
