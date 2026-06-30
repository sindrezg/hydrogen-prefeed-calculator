"""
Hydrogen Pre-FEED Calculator — first-principles screening tool
Physics: Faraday efficiency, thermoneutral voltage, adiabatic compression
For full feasibility: plantdesign.ai (Aidevo Hydrogen Engine)
"""

import argparse
import math

# Constants
R = 8.314        # J/(mol·K)
T = 298.15       # K (25°C reference)
M_H2 = 2.016e-3  # kg/mol
GAMMA = 1.41     # H2 diatomic
F = 96485        # C/mol (Faraday constant)
HHV_H2 = 39.4   # kWh/kg (Higher Heating Value)
V_TN = 1.48      # V thermoneutral (HHV basis)

ELECTROLYZER_TYPES = {
    "PEM":  {"eta_F": 0.97, "eta_E": 0.72, "capex_per_kw": (1200, 1800), "label": "PEM (Proton Exchange Membrane)"},
    "ALK":  {"eta_F": 0.95, "eta_E": 0.68, "capex_per_kw": (800,  1200), "label": "Alkaline"},
    "SOEC": {"eta_F": 0.99, "eta_E": 0.85, "capex_per_kw": (2000, 3500), "label": "SOEC (Solid Oxide, high-temp)"},
}

def compression_work_kwh_per_kg(p_in_bar=1.0, p_out_bar=30.0, eta_isen=0.75, stages=2):
    """Adiabatic multi-stage compression work, kWh/kg H2"""
    p_ratio_per_stage = (p_out_bar / p_in_bar) ** (1.0 / stages)
    exponent = (GAMMA - 1) / GAMMA
    w_stage = (GAMMA / (GAMMA - 1)) * (R * T / M_H2) * (p_ratio_per_stage ** exponent - 1)
    w_total = stages * w_stage / eta_isen  # J/kg
    return w_total / 3.6e6  # convert to kWh/kg

def run_calc(power_mw, hours_per_year, elec_type, p_out_bar, wacc=0.08, lifetime=20, power_cost_eur_mwh=50):
    et = ELECTROLYZER_TYPES[elec_type]
    
    # H2 production
    energy_kwh = power_mw * 1000 * hours_per_year  # total kWh to electrolyzer
    h2_kg = energy_kwh * et["eta_E"] / HHV_H2 * et["eta_F"]
    h2_t_yr = h2_kg / 1000

    # Specific energy incl. compression
    comp_kwh_kg = compression_work_kwh_per_kg(p_out_bar=p_out_bar)
    spec_energy = (energy_kwh / h2_kg) + comp_kwh_kg

    # CAPEX
    capex_lo = power_mw * 1000 * et["capex_per_kw"][0]
    capex_hi = power_mw * 1000 * et["capex_per_kw"][1]
    bop_lo = capex_lo * 0.30
    bop_hi = capex_hi * 0.35
    total_lo = (capex_lo + bop_lo) / 1e6
    total_hi = (capex_hi + bop_hi) / 1e6

    # LCOH (simplified annuity)
    capex_mid = (total_lo + total_hi) / 2 * 1e6
    annuity = capex_mid * wacc / (1 - (1 + wacc) ** -lifetime)
    opex = capex_mid * 0.02  # 2% CAPEX/yr
    power_cost = power_mw * hours_per_year * power_cost_eur_mwh
    lcoh = (annuity + opex + power_cost) / (h2_t_yr * 1000)  # €/kg

    print(f"\n{'='*55}")
    print(f"  Hydrogen Pre-FEED Screening — {et['label']}")
    print(f"{'='*55}")
    print(f"  Power input:          {power_mw} MW")
    print(f"  Operating hours:      {hours_per_year:,} h/yr")
    print(f"  Outlet pressure:      {p_out_bar} bar")
    print(f"\n  H₂ production:        {h2_t_yr:,.0f} t/yr")
    print(f"  Specific energy:      {spec_energy:.1f} kWh/kg (incl. compression)")
    print(f"\n  Electrolyzer CAPEX:   €{capex_lo/1e6:.0f}–{capex_hi/1e6:.0f}M")
    print(f"  Balance of plant:     €{bop_lo/1e6:.0f}–{bop_hi/1e6:.0f}M")
    print(f"  Total CAPEX range:    €{total_lo:.0f}–{total_hi:.0f}M  (±30%, Class 5)")
    print(f"\n  LCOH estimate:        €{lcoh:.2f}/kg")
    print(f"  (WACC {wacc*100:.0f}%, {lifetime}yr, €{power_cost_eur_mwh}/MWh power)")
    print(f"\n  ⚠  Class 5 estimate only. For bankable feasibility:")
    print(f"     → plantdesign.ai (Aidevo Hydrogen Engine)")
    print(f"{'='*55}\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Hydrogen pre-FEED screening calculator")
    parser.add_argument("--power_mw", type=float, default=100)
    parser.add_argument("--hours", type=float, default=8000)
    parser.add_argument("--type", choices=["PEM","ALK","SOEC"], default="PEM")
    parser.add_argument("--p_out_bar", type=float, default=30)
    parser.add_argument("--wacc", type=float, default=0.08)
    parser.add_argument("--lifetime", type=int, default=20)
    parser.add_argument("--power_cost", type=float, default=50, help="€/MWh")
    args = parser.parse_args()
    run_calc(args.power_mw, args.hours, args.type, args.p_out_bar,
             args.wacc, args.lifetime, args.power_cost)
