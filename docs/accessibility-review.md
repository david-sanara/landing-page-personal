# Human & Code — Accessibility and release review

## Scope and evidence

Primary site: https://david-sanara.web.app/
Secondary mirror: https://david-sanara.github.io/landing-page-personal/

Target: WCAG 2.2 AA, not a declaration of conformance.
Reference: https://www.w3.org/TR/WCAG22/

Automated evidence (commit 6e9df166b28eb83324c93907365530ddef52c9a7, run 48647033350):
- Chromium: 224 responsive page checks, 78 advanced checks, zero reported advanced findings.
- Firefox: 224 responsive page checks, 76 advanced checks, zero reported advanced findings.
- WebKit: 224 responsive page checks, 76 advanced checks, zero reported advanced findings.
- Lighthouse on the local homepage, technologies and projects: 100 accessibility and best practices; performance 97–100, SEO 92.
- Lighthouse reports a CSP-related robots.txt fetch failure. Independent HTTPS requests to the public robots.txt and sitemap.xml returned HTTP 200; sitemap contains 32 canonical URLs. Do not weaken CSP just to raise the Lighthouse score.
- These results describe the automated checks, not all accessibility success criteria.

## Latest release and remaining checks (10 December 2026)

- Run [48650378669](https://github.com/david-sanara/landing-page-personal/actions/runs/48650378669): all three browser jobs, quality checks and Firebase production deployment succeeded.
- Search Console ownership verified by the owner. Sitemap submitted; the owner's live inspection returned successful retrieval and permitted crawling. Sitemap processing remains unconfirmed. The homepage indexing request was refused due to the daily quota. Recheck on or after 11 December; do not repeatedly submit URLs.
- The owner reported that the previously observed iPad animation jump was resolved. This is feedback on that specific issue, not a full manual accessibility test.
- Additional regression coverage: expanded career/technology disclosures at 320 CSS px, orientation changes with disclosures or menu open, keyboard Space activation, and distinct accessible portrait link names in both languages. These new tests passed on Chromium, Firefox and WebKit in [run 48654920599](https://github.com/david-sanara/landing-page-personal/actions/runs/48654920599), along with quality and Firebase production deployment.

## Manual evidence — 10 December 2026

The owner reported a successful VoiceOver check on Mac following the Safari test instructions. All six checklist items were reported as satisfactory: name and introduction, navigation menu, distinct personal and professional portrait links, language selector, logical reading order, and link access. No issues were reported in this specific check. Exact macOS/browser versions were not supplied. This is owner-reported evidence for the tested journey, not a full-site or bilingual screen reader audit.

The owner also reported successful actual browser zoom checks at both 200% and 400% on 10 December 2026, following the Mac Chrome test instructions. At each zoom level, all six checklist items were satisfactory: no clipped text, accessible menu, working career disclosures, working technology modules, no horizontal scrolling needed to read, and images not obscuring content. No issues were reported. Exact browser version and initial viewport dimensions were not supplied; this is evidence for the tested pages and conditions, not full-site WCAG conformance.

The owner reported eight successful contrast and colour-vision accessibility checks on Mac, following the normal and increased-contrast review instructions: foreground/background text distinction, current navigation identified without colour alone, links distinguishable from ordinary text, identifiable disclosures, distinct portrait facets, effects not interfering with reading, comprehensible technology icons/colours, and comfortable use with increased contrast. No issues were reported. The report covers the tested conditions and is not an exhaustive colour-vision simulation or formal contrast compliance audit.

Mobile screen reader checks (iPhone/iPad VoiceOver and Android TalkBack) are deferred because the devices are not currently available. They remain open; no pass is claimed.

## Remaining manual acceptance checks

Record date, browser/device, language, exact page, steps, expected/observed result, and pass/fail for each check.

| Check | Expected outcome |
| --- | --- |
| Further macOS VoiceOver coverage; iPad Safari + VoiceOver; iPhone Safari + VoiceOver | Landmarks and headings can be navigated, the two portrait links are distinct, language switch is announced, all content and controls are reachable. |
| Android Chrome + TalkBack (if available) | Same core tasks are possible with touch exploration and screen reader activation. |
| Keyboard on desktop | Skip link is first; Enter reaches main; Tab and Shift+Tab reach every link; Enter/Space operate native disclosures; focus remains visible. |
| Further browser zoom 200% coverage across remaining pages/languages | Text and controls remain readable, complete and usable. Check navigation, project descriptions, contact links and open disclosures. |
| Confirm browser zoom 400% with recorded 1280 CSS px initial viewport (approx. 320 CSS px reflow), remaining pages/languages | Content remains usable without scrolling in two directions, except content genuinely requiring two-dimensional layout. |
| Text spacing | Line height 1.5, paragraph spacing 2em, letter spacing .12em and word spacing .16em do not remove or conceal content. |
| Further contrast coverage and real-device reduced motion | Controls and current navigation remain distinguishable without color alone; no necessary action relies on animation. |
| Touch portrait, iPad both orientations | Tap each half once; correct page opens, no distracting flash or position jump. Rotate with menu closed and open. |
| Small viewport and landscape | Header and expanded menu do not prevent reaching content. |
| Spanish/English | Navigation, page language, labels, and accessible names are correct in both versions. |
| External links and visual content | Destinations and alternative text are meaningful; no essential content requires sound. |

Representative pages: index, human, code, technologies, projects, contact, accessibility, music, games, comics, cinema, books, travel, zarot, appxmen, human-code; review both languages.

## Release procedure

1. Browser and quality jobs must pass before Firebase production deployment.
2. Advanced automated findings now fail the browser job.
3. Firebase deploy stages only approved public files, verifies content and HTTP security headers, and checks prohibited development paths. GitHub Pages runs its own deployment and is the secondary mirror.
4. Record manual checks as actually performed; do not mark a check passed based on an emulator or automated result alone.

## Search Console (owner action)

Use https://search.google.com/search-console/ and add the URL-prefix property https://david-sanara.web.app/.
Prefer HTML meta-tag verification; the site owner must obtain the exact public verification tag from Google. Do not share account passwords or OAuth tokens. Keep the tag after verification.
After ownership is verified, submit sitemap.xml and inspect the homepage URL. Search Console does not guarantee indexing or search rankings. No Analytics, billing, or Firebase plan upgrade is required for this procedure.

## Maintenance

Keep the Firebase project on Spark. Do not add credentials, private records, or billing accounts to this repository. Re-run checks after content, CSS, configuration, or dependency changes. Document any remaining limitations on the accessibility page.
