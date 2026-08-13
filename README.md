# Ditsy Florals — Seamless Patterns

A small, static gallery of AI-generated ditsy-floral seamless pattern tiles, published by
Vibe Org. Live at **https://djsluxx.github.io/seamless-patterns/**.

Made with AI. These patterns were generated with Stable Diffusion XL on our own hardware, then
selected, checked and prepared by us.

## What's here

- **5 free tiles**, full size (4000×4000px JPG), downloadable directly from the site with no
  account, no email, and no form — `assets/free/`.
- A **preview gallery** of all 49 tiles in the companion pattern pack (thumbnails only, ≤600px,
  JPEG q≤82) — `assets/previews/`.
- A plain-English [`LICENSE.txt`](LICENSE.txt) for the 5 free files, and a
  [privacy policy](privacy.html).
- The full 49-tile pack is a separate product, linked from this page — this repo does not sell
  anything itself, it is a source repository for a static site.

## How the site is built

Every image on the site is generated from local JPG masters by
[`scripts/build_previews.py`](scripts/build_previews.py) — a uniform (never cropped) resize +
re-encode, because cropping a seamless tile's edge does not preserve its seam match. The masters
themselves are not part of this repo (see `.gitignore` and the note below); the script documents
exactly how to regenerate every shipped image from them.

```
python scripts/build_previews.py --source-tiles <path-to-49-jpg-masters> --source-sampler <path-to-5-free-jpg-masters>
```

Before every push, [`scripts/preflight_check.py`](scripts/preflight_check.py) walks the actual
`git ls-files` output and fails the build if anything tracked is over 1 MB (outside the 5
explicitly-exempted free tiles) or matches a banned path (`prompts*`, `*.zip`, `tiles/`, `gen_*`,
`rejected/`) — a guardrail against ever accidentally publishing the source pack.

```
python scripts/preflight_check.py
```

## Licensing

The 5 free tiles are covered by [`LICENSE.txt`](LICENSE.txt): a non-exclusive commercial-use
permission, granted the moment you download the files. No purchase, signup, or agreement is
required or implied. AI-generated images generally cannot be registered for copyright — see the
license file for what that means in practice.

## Takedown

Think one of these looks like your design? Email danielsalama88@gmail.com with a link and we
will take it down first and discuss afterwards. We would rather remove a pattern than argue
about one.

## Contact

Vibe Org · danielsalama88@gmail.com
