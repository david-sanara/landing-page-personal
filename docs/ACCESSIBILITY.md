# Accessibility and responsive acceptance criteria

Target: WCAG 2.2 AA, not a claim of conformance until manual and automated reviews are complete. Reference: https://www.w3.org/TR/WCAG22/

- Reflow at 320 CSS pixels and intermediate viewport widths; no overlapping headings. Test both languages and both orientations.
- Text enlargement and user-defined spacing must preserve content. No clipping as a layout fix.
- Keyboard navigation, visible focus, meaningful link names, logical headings, language tags and landmarks.
- VoiceOver (Safari/iOS), NVDA (Windows), TalkBack (Android): manual reading order, labels, disclosures and navigation checks.
- Deaf and hard-of-hearing visitors: no information conveyed by audio alone. If video or audio is added, provide appropriate captions, transcripts and visual alternatives. Spotify is an optional external link; no autoplay.
- Low vision and color vision differences: adequate contrast, text labels in addition to color, forced-colors review.
- Reduced motion respected; avoid flashing and uncontrolled animation.
- Touch controls and direct links; no hover-only functionality.
- Automated axe and Playwright supplement manual review; they cannot establish full conformance.

Regression: English experience heading overlapped its neighbouring column in the 0.3 preview. Constrain typography to actual column width and assert heading text rectangles do not escape or overlap adjacent content.
