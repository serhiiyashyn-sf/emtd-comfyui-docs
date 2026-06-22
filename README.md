# EMTD ComfyUI Pipeline Docs

Non-technical how-to documentation for the **Empire: Titans & Dragons** world-map asset pipelines, built in **ComfyUI on RunPod**.

## View

Open `index.html` in a browser, or serve the folder:

```
python3 -m http.server 8899
```

Then visit <http://localhost:8899>.

Every page is self-contained (images embedded) except the Buildings walkthrough video, which is referenced from `assets/buildings/` — keep the `assets/` folder alongside the HTML.

## Contents

- **Overview** — `index.html`
- **Setup** — RunPod, ComfyUI & API key
- **World Map Animation** — Character Walking
- **Character Views** — Front View, Multiple Angles
- **Buildings** — T2I (generate), I2I (refine)

## Editing

Sources live in `_src/`. Edit the page sources in `_src/pages/` (and the shared `_src/partials/`), then rebuild:

```
python3 _src/build.py
```

This regenerates the self-contained HTML pages in the repo root.
