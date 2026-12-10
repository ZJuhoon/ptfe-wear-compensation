# Axial Force Compensation for a Filled-PTFE Seal under Wear

Wear simulation and gland-compensation study of a filled-PTFE lip seal on a **Ø22 mm**
reciprocating shaft. The seal loses radial contact pressure as it wears; the gland is then
pushed in by a small additional displacement to restore the original radial reaction force.

The deliverable is a **wear → gap → required compensation → force increment** chain, with every
step backed by a committed CSV table:

```
revolution count  →  wear depth  →  contact pressure drop  →  gland travel  →  added preload
```

---

## 1. Model

| Item | Value |
|---|---|
| Seal material | filled PTFE (virgin PTFE used as a contrast case) |
| Shaft | Ø22 mm, 20 µm radial interference |
| Contact band | z = −5.075 … −1.575 mm, width 3.5 mm |
| Initial peak contact pressure | 4.3177 MPa |
| Initial mean contact pressure | 1.9817 MPa |
| Initial normal force | 359.96 N |
| Initial gland axial force | 1476 N |
| Radial reaction (RFX) | 253.11 N |
| Solver | ANSYS MAPDL, 2D axisymmetric, penalty contact |

Wear is applied with ANSYS `TB,WEAR,,,ARCD` (Archard). The wear increment is

```
dh ∝ (K / H) · p^m · v^n · dt        with        k_s = K / H
```

where `k_s` is the specific wear rate and `H` the material hardness.

**Unit correction that matters.** The vendor data sheet gives a wear factor of
`6×10⁻¹⁰ in³·min/(lb·ft·hr)` (ASTM D3702). Converting to SI:

```
1 in³ = 16387.064 mm³,  1 lbf·ft = 1.35581795 N·m,  min/hr = 1/60
factor = 16387.064 / 1.35581795 / 60 = 201.4413
k_s = 6×10⁻¹⁰ × 201.4413 ≈ 1.21×10⁻⁷ mm³/(N·m)
```

The `k_s` value may **not** be entered directly as Archard constant `C1`: `C1 = K` is paired with
`C2 = H`, and `H` for the filled grade was not available. The committed note
(`input/material/R56_wear_factor_TBWEAR_note.md`) records this as MISSING rather than inventing a
value; the wear rate is therefore used as a **sensitivity parameter**, not a calibrated constant.

---

## 2. Results

### 2.1 Wear accumulation (filled PTFE, `k_s = 1.21×10⁻⁷ mm³/(N·m)`)

| Revolutions | Slip | Max wear depth | Mean wear depth | Wear volume |
|---:|---:|---:|---:|---:|
| 5 000 | 345.6 m | 0.181 µm | 0.078 µm | 0.0117 mm³ |
| 10 000 | 691.2 m | 0.361 µm | 0.156 µm | 0.0234 mm³ |
| 15 000 | 1 036.7 m | 0.542 µm | 0.234 µm | 0.0351 mm³ |

### 2.2 Compensation step

The gland is advanced until the radial reaction returns to the unworn value (253.11 N):

| Revolutions | Worn RFX | Added gland travel | Added axial force | Compensated RFX | Residual |
|---:|---:|---:|---:|---:|---:|
| 5 000 | 249.69 N | 1.1 µm | +34.7 N | 253.07 N | −0.04 N |
| 10 000 | 248.43 N | 1.5 µm | +47.4 N | 253.09 N | −0.02 N |
| 15 000 | 247.67 N | 1.8 µm | +56.9 N | 253.13 N | +0.02 N |

The gland axial force rises from 1476 N to 1511 / 1523 / 1533 N respectively. Note that restoring
the *radial reaction* does not restore the original *pressure distribution* — the compensated peak
pressure is 4.49–4.52 MPa vs. 4.32 MPa initially, which is why the tables report both.

### 2.3 Load balance and mesh independence

Every case is checked for force closure: gland axial `FY` is balanced by the rear-seat reaction
with an axial residual of 0.0 N, and the shaft radial reaction balances the contact resultant.

Mesh independence used a parametric element size around the contact band. The baseline
`e = 0.25 mm` is the only converged case that also preserves the contact set; refining to
`e = 0.20 mm` shifts peak pressure by **+20.1 %** while the reaction force moves only +3.7 %,
and `e = 0.15 mm` fails to converge — so the pressure-based acceptance must use `e = 0.25 mm`
and the force-based results are stable across sizes. This is documented in
`docs/thesis/03_结果数据表/原始CSV副本/mesh_independence_v4.csv`.

### 2.4 A definition trap worth documenting

The worn "residual gap" inside the contact band is **negative** (−2.5 to −2.8 µm) because it is
penalty interference, not a physical opening. The positive ~16 µm value on the rear flank is a
non-contact leg and is **not** a sealing clearance. Conflating the two produces an apparent leak
path that does not exist; the committed `thesis_task1_wear_gap.csv` keeps both columns and labels
them explicitly.

---

## 3. Repository layout

```
figures/
  wear_gap/    wear-vs-revolution, pressure along lip, clearance distribution,
               gland force, mesh sensitivity
docs/
  reports/     dated diagnosis and gate-review notes (the working trail)
  thesis/      full analysis report (PDF), thesis chapter draft, result workbook,
               and the original CSV copies behind every table above
scripts/       STEP parsing, deck generation, CSV building, plotting utilities
input/
  material/    wear-factor unit conversion, material assignment, data provenance
  mesh_check/  engineering parameters and mesh verification inputs
```

## 4. Reproducing

The result tables are plain CSV; the figures are Python (matplotlib) from those CSVs.
`scripts/` contains the deck generators and the post-processing used with MAPDL 2025 R2.
Solver databases (`.db`, `.rst`) and the CAD model are not included.

## 5. Provenance and limitations

- Wear coefficient: vendor volume wear factor, converted; pair, roughness and p·v are not the
  service conditions → **sensitivity study, not a calibrated wear law**.
- Hardness `H` and the Archard pressure/velocity exponents are recorded as MISSING/ASSUMED.
- Wear is applied as a prescribed depth on the lip band, not as a coupled moving contact.
- The compensation displacement is a *quasi-static* result: it answers "how far must the gland
  move", not "how does the seal behave during the next cycle".

---

## Gallery

**Wear depth vs. revolution count** — 0.18 / 0.36 / 0.54 µm at 5 000 / 10 000 / 15 000 rev.

![Wear depth vs revolutions](figures/gallery/wear_vs_revolution.png)

**Contact pressure along the lip band** — the peak drops as the lip wears.

![Pressure along the lip band](figures/gallery/pressure_lip_distribution.png)

**Mesh independence** — peak pressure is mesh-sensitive (+20 % at e = 0.20 mm), the reaction
force is not (+3.7 %); this is why the acceptance uses e = 0.25 mm.

![Mesh independence](figures/gallery/mesh_sensitivity_v4.png)

**Compensation: radial reaction vs. added gland displacement**.

![Compensation RFX vs displacement](figures/gallery/compensation_rfx_vs_disp.png)

**Clearance distribution after wear and after compensation**.

![Clearance distribution](figures/gallery/clearance_gap_distribution.png)
