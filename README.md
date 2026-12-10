# David Sanara — Human & Code

Personal portfolio redesign. Work in progress on `feature/portfolio-v2`; the original site on `main` is unchanged.

## Preview locally

From the repository root:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/prototype/ (Spanish) or /prototype/en.html (English).

## Checks

```sh
python3 -m unittest discover -s tests -v
```

These smoke tests check local asset paths, internal navigation, basic markup structure and selected privacy constraints. They do not replace browser, accessibility, security or performance audits.

## Design

Human / Code split portrait, bilingual editorial storytelling, native disclosure controls and progressive pointer lighting. No runtime framework or external scripts in the prototype.

See [requirements](docs/PORTFOLIO-V2.md). Asset rights, metadata, history and release checks remain pending. Do not deploy the prototype as the final site.
