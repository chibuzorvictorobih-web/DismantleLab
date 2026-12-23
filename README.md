# DismantleLab

**Equipment Dismantling and Segmentation Planner**

DismantleLab is an interactive Python engineering tool for exploring equal-division segmentation of uniform pipes, open-ended cylindrical shells and rectangular plates. It calculates material inventory, piece dimensions, shared boundary length and illustrative scenario costs, then screens and ranks alternative designs against user-defined geometric limits.

> Conceptual engineering model only. It does not produce an approved dismantling, cutting, lifting, waste-handling or radiological work plan.

## What it does

- Calculates exact cylindrical annulus or rectangular plate volume and mass.
- Builds axial/width division grids with an interactive developed segmentation map and a browser-compatible isometric cylinder view, with optional interactive 3D (requires WebGL).
- Checks equal-piece mass, axial length and developed width against user-defined limits.
- Estimates boundary length, illustrative time and cost using editable assumptions.
- Enumerates the bounded integer design space; ranks feasible plans by cost, time or piece count.
- Exports the selected scenario (JSON or CSV) and all passing alternatives (CSV).

## Quick start

Use Python 3.12 (tested) and open a terminal in the directory containing `app.py`.

```bash
python -m venv .venv
```

Activate it:

- Windows PowerShell: `.\.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal (normally http://localhost:8501).

## Example workflow

1. Choose **Cylindrical shell**, set length 4 m, outside diameter 1.8 m, wall thickness 12 mm and density 7,850 kg/m³.
2. Set maximum piece mass to 250 kg, axial length to 1.5 m and developed width to 2 m.
3. Review a 3 × 3 segmentation in **Design plan**.
4. Open **Compare & optimize** and select a ranking objective.
5. Export scenario inputs and outputs as a JSON file or CSV.

This illustrative case produces approximately 2,116.55 kg of metal, nine pieces of 235.17 kg each, and 23.23 m of shared boundary length. With a hypothetical effective rate of 2 m/h, 10 min per seam, 50 CU/h and 10 CU/piece, the conceptual estimate is 12.45 hours and 712.53 CU (zero fixed cost). These are arithmetic examples, not field estimates.

## Model and verification

See [MODEL.md](MODEL.md) for definitions, derivations, assumptions and hand-check cases. The app also exposes these equations directly. Density presets are approximate examples; all time and cost rates are hypothetical and editable.

Run the deterministic model and Streamlit interaction tests:

```bash
python -m unittest discover -s tests -v
```

The tests cover the annular volume identity, planar mass conservation, closed-boundary counting, no-split and single-sector cases, invalid inputs, constraints, optimization, geometry switching and invalid/empty-dashboard states. GitHub Actions runs the same suite.

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository named `DismantleLab`.
2. Upload all extracted files and directories, including hidden configuration folders, to the repository root. Keep `app.py` at the root.
3. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) and create a new app.
4. Select that repository and branch, set the main file to `app.py`, choose Python 3.12 if prompted, and deploy.
5. Open the resulting live app and rerun the example workflow.

No API key, credential, external database or network service is required at runtime.

## Structure

```text
app.py                     Interactive dashboard
dismantlelab/model.py      Geometry, estimates, constraints and search
dismantlelab/visuals.py    Plotly developed, isometric and optional 3D visualizations
tests/test_model.py        Analytical verification
tests/test_app.py          Streamlit interaction checks
examples/                  Reproducible illustrative scenario
MODEL.md                   Mathematical model and limitations
requirements.txt           Runtime dependencies
.streamlit/config.toml     Theme and local configuration
.github/workflows/tests.yml Automated tests
```

## Intended use

Preliminary educational comparison of material segmentation concepts, including industrial equipment and decommissioning contexts. The tool does not assess physical suitability, actual dismantling methodology, structural stability, access, contamination, exposure, waste classification or transport envelopes. Developed width is a surface distance rather than a curved piece's bounding dimension. Consult qualified engineering and site specialists for real work.
