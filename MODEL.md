# Analytical model

All dimensions inside the calculation engine are SI: length in m, mass in kg, density in kg/m³, time in hours. The interface converts wall thickness from millimetres to metres.

## 1. Material inventory

### Pipe or open-ended shell

Define outer diameter D, inner diameter d = D − 2t, wall thickness t and axial length L, with 0 < t < D/2. For uniform density rho,

- Annular area = pi(D² − d²)/4 = pi t(D − t)
- Material volume = pi t(D − t)L
- Mid-wall developed width B = pi(D − t)
- Mass M = rho V

This is the exact annular volume, not a thin-wall approximation. The mid-wall surface is used as a geometric reference for boundary-length estimation.

### Rectangular plate

Define axial length L, actual width B and thickness t. V = LBt and M = rho V.

## 2. Equal segmentation

Let n be the number of axial divisions and m the number of across-width divisions (circumferential sectors for cylinders).

- Piece count N = nm
- Piece mass M/N
- Piece axial length L/n
- Piece developed width B/m
- Cylinder sector angle = 360°/m

The total modeled piece mass equals original mass. Kerf and scrap mass are neglected. Developed width for a curved piece is a surface arc, not its largest physical dimension.

## 3. Shared boundaries

Axial division creates n−1 transverse boundary lines, each spanning developed width B. For a flat plate, m across divisions require m−1 longitudinal lines. A closed cylinder requires m longitudinal boundary lines when m > 1, because the split at the closing edge is a shared boundary. With m = 1 no longitudinal line is needed.

Let k = m−1 for a plate; k = m for a cylinder with m > 1, otherwise k = 0.

- Total path length S = (n−1)B + kL.
- Seam-line count J = n−1+k.

This counts distinct continuous geometric lines, not number of individual passes, actual cuts or a sequence of actions.

## 4. Illustrative time and cost

User inputs are effective path rate v (m/h), allowance a (min per line), effective hourly cost ch, per-piece cost cp, and fixed cost cf.

- Active hours = S/v
- Allowance hours = Ja/60
- Total hours T = S/v + Ja/60
- Estimated cost C = T ch + N cp + cf

A one-piece plan has zero boundary path and time but retains any fixed and per-piece costs. Cost and time estimates do not represent real-world rates; the default inputs are hypothetical.

## 5. Screening and bounded optimization

A candidate passes only when its equal-piece mass, axial length and developed width are each no greater than the specified limit (relative numerical tolerance 1e−12). The search enumerates each integer pair within the selected finite bounds (up to 40 × 24 in the app). It returns feasible plans in increasing objective order, breaking ties using secondary cost/time/count metrics and enumeration order. It cannot guarantee an optimum outside the search space or physical feasibility.

## 6. Independent verification examples

| Example | Hand calculation | Expected result |
|---|---|---|
| 2 × 1 × 0.01 m plate, density 7850 | 2 × 1 × 0.01 × 7850 | 157 kg |
| Same plate, 2 × 2 grid | 157/4; (2−1)×1 + (2−1)×2 | 39.25 kg/piece; 3 m boundary |
| 3 m pipe, D=0.5 m, t=0.01 m | pi/4 × (0.5²−0.48²) × 3 | 0.0461814 m³ |
| 4 m shell, D=1 m, t=0.01 m, 3 × 2 grid | 2 × pi × 0.99 + 2 × 4 | 14.22035 m boundary |
| One undivided piece | n=m=1 | Zero boundary length |

For the plate verification case with v=2 m/h, a=10 min, ch=50, cp=10, cf=5: total hours = 3/2 + 20/60 = 1.833333 h; cost = 1.833333×50 + 4×10 + 5 = 136.666667 CU.

## 7. Exclusions

Uniform ideal geometry; no flanges, caps, supports, weld reinforcement, internals, gradients or contents. No actual equipment cutting process, pass count, kerf, lifting, rigging, structural response, radiological or contamination assessment, waste classification, tooling, or packing/transport calculation. Numerical tests establish internal consistency, not empirical field validation.
