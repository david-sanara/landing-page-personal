# David Sánchez (David Sanara) — Human & Code

[Portfolio en español](https://david-sanara.github.io/landing-page-personal/) · [English portfolio](https://david-sanara.github.io/landing-page-personal/index-en.html)

A bilingual personal and professional portfolio built with static HTML and CSS and native browser interactions. No runtime JavaScript, framework, third-party tracking or external runtime dependencies.

## Development

- Production is deployed from `main` via GitHub Pages; changes are validated in short-lived branches before merging.
- Start a local preview with `python3 -m http.server 8000`.
- GitHub Actions runs Playwright tests in Chromium, Firefox and WebKit across seven viewport/touch configurations, checks navigation and reduced motion, verifies CSP, and runs axe-core accessibility audits.
- Lighthouse measures selected pages on mobile and desktop. Local-preview SEO results may differ from the actual public URL; the workflow reports both.
- The accessibility target is WCAG 2.2 AA, not a claim of certified conformance. Manual review with assistive technology and physical devices remains necessary. [Accessibility information](https://david-sanara.github.io/landing-page-personal/accessibility.html).
- GitHub Pages supplies HTTPS and HSTS; the site uses document-level CSP and referrer policy. Custom HTTP-only security headers are not under this static site's control.

The original classroom version is preserved in `archive/portfolio-original`. No source code from private projects is included.

## Firebase Hosting migration (preview and live)

Independent Spark project and site: `david-sanara`. GitHub Pages remains the canonical public origin until verification and migration approval. The default firebase.json is for previews and includes X-Robots-Tag: noindex. The separate firebase.production.json retains the security headers but allows indexing. Production staging rewrites canonical, alternate, social and sitemap URLs to the live Firebase origin.

From the repository root, run `python3 scripts/prepare-hosting.py` and inspect the output directory. Then run `firebase hosting:channel:deploy review --project david-sanara --expires 1d`. Only explicitly allowlisted tracked static files are staged. Do not run `firebase init`, change billing, or deploy other resources. No Firebase SDK is required. No credentials belong in the repository.

After CI and preview review, publish from the repository root with `python3 scripts/prepare-hosting.py --production` followed by `firebase deploy --only hosting --project david-sanara --config firebase.production.json`. Verify the live site before switching public profile links. Keep the Spark plan; no billing or credentials in Git.
