# David Sánchez (David Sanara) — Human & Code

[Portfolio en español](https://david-sanara.web.app/) · [English portfolio](https://david-sanara.web.app/index-en.html) · [GitHub Pages mirror](https://david-sanara.github.io/landing-page-personal/)

A bilingual personal and professional portfolio built with static HTML and CSS and native browser interactions. No runtime JavaScript, framework, third-party tracking or external runtime dependencies.

## Development

- Firebase Hosting is the primary public site; GitHub Pages is a secondary copy. Changes are validated before release.
- Start a local preview with `python3 -m http.server 8000`.
- GitHub Actions runs Playwright tests in Chromium, Firefox and WebKit across seven viewport/touch configurations, checks navigation and reduced motion, verifies CSP, and runs axe-core accessibility audits.
- Lighthouse measures selected pages on mobile and desktop. Local-preview SEO results may differ from the actual public URL; the workflow reports both.
- The accessibility target is WCAG 2.2 AA, not a claim of certified conformance. Manual review with assistive technology and physical devices remains necessary. [Accessibility information](https://david-sanara.github.io/landing-page-personal/accessibility.html).
- GitHub Pages supplies HTTPS and HSTS; the site uses document-level CSP and referrer policy. Custom HTTP-only security headers are not under this static site's control.

The original classroom version is preserved in `archive/portfolio-original`. No source code from private projects is included.

## Firebase Hosting migration (preview and live)

Independent Spark project and site: `david-sanara`. Firebase is the approved primary public origin. Both copies declare the Firebase URLs as canonical and use Firebase language alternates and social metadata. The mirror remains browsable; search engines choose their own canonical. The default firebase.json is for previews and includes X-Robots-Tag: noindex. The separate firebase.production.json retains the security headers but allows indexing. Production staging preserves the primary Firebase canonical URLs and generates its sitemap.

From the repository root, run `python3 scripts/prepare-hosting.py` and inspect the output directory. Then run `firebase hosting:channel:deploy review --project david-sanara --expires 1d`. Only explicitly allowlisted tracked static files are staged. Do not run `firebase init`, change billing, or deploy other resources. No Firebase SDK is required. No credentials belong in the repository.

After CI and preview review, publish from the repository root with `python3 scripts/prepare-hosting.py --production` followed by `firebase deploy --only hosting --project david-sanara --config firebase.production.json`. Verify the live site before switching public profile links. Keep the Spark plan; no billing or credentials in Git.

## Automatic production releases

The existing Portfolio browser checks workflow runs Firebase deployment only on main after all browser and quality jobs succeed. It skips deployment until the repository secret `FIREBASE_SERVICE_ACCOUNT_DAVID_SANARA` is configured. The Firebase CLI integration (`firebase init hosting:github --project david-sanara`) can provision that secret directly in GitHub; do not commit generated duplicate workflows or credentials. Use a disposable checkout for the authorization step. A manual workflow dispatch on main also runs the checks and, if authorized, publishes Hosting. No pull request receives the deploy credential. The release step checks the account project, stages only approved public files, skips stale commits, and validates the live content and HTTP headers after publishing. Keep the Firebase project on Spark. Do not use a personal login token or enable billing.

## Static and live audit

The quality job runs `python3 scripts/audit-static.py` after production staging, checking canonical and alternate URLs, sitemap coverage and approved local runtime assets. The release verifier compares all staged files except the custom 404 (checked separately), checks security headers and rejects exposed development paths on Firebase. Lighthouse scores are lab results; real-device and assistive-technology reviews remain necessary. GitHub Pages is a public repository mirror, not subject to the Firebase allowlist. Do not put credentials or private content in the repository or its history.

The advanced accessibility tests exercise keyboard navigation, 200% root text sizing, WCAG text-spacing overrides and forced colors in Chromium. Layout/focus observations fail the browser job if found; they are not a certification or a substitute for real browser zoom and screen reader testing.

See [the accessibility and release review](docs/accessibility-review.md) for the automated evidence, manual acceptance checks and Search Console setup.

For a short Spanish real-device review, see [Prueba manual rápida](docs/prueba-manual-es.md). Automated reflow and orientation tests supplement but do not replace browser zoom and assistive-technology testing.
