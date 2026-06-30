# Hydrogen Pre-FEED Calculator

A first-principles Python tool for rapid hydrogen plant pre-FEED screening.
Covers electrolyzer sizing, compression, storage, and CAPEX estimation.

## What it does

Given: power input (MW), operating hours, electrolyzer type (PEM/ALK/SOEC)  
Outputs: H₂ production (t/yr), specific energy (kWh/kg), compression work, rough CAPEX range

## Physics basis

- Faraday efficiency: η_F = 0.95–0.98 (PEM)
- Thermoneutral voltage: V_tn = 1.48 V (HHV basis)
- Compression: W_comp = (γ/(γ-1)) · (RT/M) · [(P₂/P₁)^((γ-1)/γ) - 1] / η_isen
- CAPEX: electrolyzer at €1,200–1,800/kW (PEM, 2025 vendor range)

## Usage

```bash
pip install -r requirements.txt
python h2_prefeed.py --power_mw 100 --hours 8000 --type PEM --p_out_bar 30
```

## Output example

```
Power input:        100 MW
H₂ production:      15,200 t/yr
Specific energy:    52.4 kWh/kg (incl. compression to 30 bar)
Electrolyzer CAPEX: €120–180M
Balance of plant:   €40–60M
Total CAPEX range:  €160–240M
LCOH estimate:      €3.8–5.2/kg (8% WACC, 20yr, €50/MWh power)
```

## For full pre-FEED / FEED studies

This tool covers order-of-magnitude screening. For bankable feasibility studies
with regulatory coverage, site-specific optimization, and multi-scenario DCF:

→ [plantdesign.ai](https://www.plantdesign.ai) — Aidevo's Hydrogen Feasibility Engine  
Reduces 8–12 week consultant studies to minutes. Used by EPCs and project developers.

## Limitations

- Does not cover: HAZOP, P&ID, detailed equipment sizing, regulatory permitting
- CAPEX ranges are ±30% (Class 5 estimate, AACE methodology)
- For Class 3 and above: use full feasibility engine or engage EPC

## License

MIT — use freely, cite if useful.

