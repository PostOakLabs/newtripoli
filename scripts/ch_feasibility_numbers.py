#!/usr/bin/env python3
"""
Reproduce every derived number in the two Cognitive Husbandry feasibility papers.

  Paper 1: "The Science in Cognitive Husbandry: A Feasibility Audit of a
            Speculative Scenario"        (cognitive-husbandry-feasibility.html)
  Paper 2: "Bionics Feasibility: Iterating a Biological Brain Toward a
            Synthetic Substrate"         (cognitive-husbandry-bionics-feasibility.html)

Standard library only (Python >= 3.8). Run from anywhere:

    python scripts/ch_feasibility_numbers.py           # print every quantity
    python scripts/ch_feasibility_numbers.py --check   # also assert the values
                                                       # quoted in the papers

Every quantity is printed with the equation number or section it belongs to,
so a reader can trace any figure in either paper back to its inputs. Inputs
that are assumptions (not measurements) are marked ASSUMPTION. Scenario
figures for the Sahara (25 W/m2, 9.2e6 km2, 230 TW) mirror
ch-sims/data/canon.js.

Code: MIT. Author: Tim Swanson / Post Oak Labs.
"""
import math
import sys

# ----------------------------------------------------------------- constants
C = 2.99792458e8          # m/s, speed of light (exact)
G = 6.67430e-11           # m^3 kg^-1 s^-2 (CODATA 2018)
K_B = 1.380649e-23        # J/K (exact, SI 2019)
N_A = 6.02214076e23       # 1/mol (exact)
M_H = 1.6735575e-27       # kg, hydrogen atom
LY = 9.4607304725808e15   # m, light year
AU = 1.495978707e11       # m (exact, IAU 2012)
YEAR = 3.15576e7          # s, Julian year
TNT_MT = 4.184e15         # J per megaton TNT
F0_BOL = 2.518021002e-8   # W/m^2, IAU 2015 B2 zero point of apparent bolometric magnitude

GM_JUP = 1.26686534e17    # m^3/s^2
R_JUP = 7.1492e7          # m, equatorial
V_JUP = 13.07e3           # m/s, mean orbital speed

CHECKS = []               # (label, computed, quoted, rel_tol)
ROWS = []


def show(label, value, unit="", note=""):
    if isinstance(value, float):
        txt = f"{value:.4g}"
    else:
        txt = str(value)
    ROWS.append(f"  {label:<58s} {txt:>12s} {unit:<10s} {note}")
    return value


def check(label, computed, quoted, rel_tol=0.05):
    CHECKS.append((label, computed, quoted, rel_tol))


def header(t):
    ROWS.append("")
    ROWS.append(t)
    ROWS.append("-" * len(t))


def landauer(T):
    return K_B * T * math.log(2)


def bol_mag(flux):
    return -2.5 * math.log10(flux / F0_BOL)


# ============================================================ PAPER 1
header("PAPER 1 · §5.1 Delivery: probe and impact (Eqs. 1-3)")
d = 0.218                                 # m, bowling-ball diameter (scenario)
rho_os = 22.59e3                          # kg/m^3, osmium
V = math.pi / 6 * d**3
m = show("probe volume", V * 1e6, "cm^3") and rho_os * V
show("probe mass m", m, "kg")
check("probe mass 122 kg", m, 122, 0.02)
v = 0.1 * C
beta = v / C
gamma = 1 / math.sqrt(1 - beta**2)
show("Lorentz factor gamma at 0.1c", gamma)
KE_rel = (gamma - 1) * m * C**2           # Eq. 1
KE_cls = 0.5 * m * v**2
show("KE relativistic (gamma-1) m c^2  [Eq.1]", KE_rel, "J")
show("KE classical 1/2 m v^2", KE_cls, "J", f"(differs by {100*(KE_rel/KE_cls-1):.2f}%)")
check("KE 5.5e16 J", KE_rel, 5.5e16)
show("KE in megatons TNT", KE_rel / TNT_MT, "Mt")
check("13 Mt", KE_rel / TNT_MT, 13, 0.06)
show("mass-driver draw at 10% wall-plug", KE_rel / 0.10, "J")
p = gamma * m * v
show("momentum gamma m v", p, "N s")
check("momentum 3.7e9", p, 3.7e9)
e_spec = KE_rel / m                       # Eq. 2
show("specific KE at 0.1c  [Eq.2]", e_spec, "J/kg")
check("specific KE 4.5e14", e_spec, 4.5e14)
M_os = 0.19023                            # kg/mol
for H in (630e3, 746e3):
    show(f"osmium latent heat of vaporization ({H/1e3:.0f} kJ/mol)", H / M_os, "J/kg")
e_vap_total = 4.5e6                       # J/kg, latent + sensible from ambient (paper's mid value)
show("specific-energy margin e_spec / e_vap  [Eq.3]", e_spec / e_vap_total, "x")
check("margin ~1e8", e_spec / e_vap_total, 1e8, 0.05)
show("specific KE at 1 km/s", 0.5 * 1e3**2, "J/kg")

header("PAPER 1 · §5.1 Gravity-assist braking at 0.1c (Eqs. 4-6)")
theta = 2 * GM_JUP / (R_JUP * v**2)        # Eq. 4, small-angle hyperbolic deflection, b = R_J
show("deflection theta = 2GM/(b v^2), grazing Jupiter  [Eq.4]", theta, "rad")
check("theta 3.9e-6", theta, 3.9e-6)
show("transverse dv = v*theta", v * theta, "m/s")
check("118 m/s", v * theta, 118, 0.02)
dv_helio = V_JUP * theta                   # Eq. 5
show("heliocentric speed change dv ~ v_J*theta  [Eq.5]", dv_helio, "m/s")
check("0.05 m/s", dv_helio, 0.05, 0.05)
show("passes at constant v: v / dv", v / dv_helio, "passes")
check("6e8 passes const", v / dv_helio, 6e8, 0.05)
k = 2 * GM_JUP * V_JUP / R_JUP             # dv/dN = -k / v^2  ->  N = (v0^3 - v1^3)/(3k)
v1 = 30e3
N_int = (v**3 - v1**3) / (3 * k)           # Eq. 6
show("passes integrated, 0.1c -> 30 km/s  [Eq.6]", N_int, "passes")
check("2e8 passes integrated", N_int, 2e8, 0.05)
show("twice-orbital-velocity bound per pass", 2 * V_JUP, "m/s")

header("PAPER 1 · §5.1 ISM erosion at 0.1c over 10^3 ly (Eqs. 11-12)")
A = math.pi * (d / 2) ** 2
show("probe frontal area A", A, "m^2")
L = 1e3 * LY
dust_to_H = 0.01                           # dust / hydrogen mass ratio (Draine & Li 2007, Table 3)
for n_H in (0.1, 1.0):                     # cm^-3, ASSUMPTION: range for a 10^3-ly path
    rho_gas = 1.4 * M_H * n_H * 1e6        # kg/m^3, 1.4 accounts for helium
    rho_dust = dust_to_H * M_H * n_H * 1e6
    sig_dust = rho_dust * L                # kg/m^2 swept
    E_dust = 0.5 * sig_dust * v**2         # Eq. 11, J/m^2
    show(f"n_H={n_H}: dust column swept", sig_dust, "kg/m^2")
    show(f"n_H={n_H}: dust energy fluence on nose  [Eq.11]", E_dust, "J/m^2")
    show(f"n_H={n_H}: dust energy on probe", E_dust * A, "J")
    for f in (0.01, 0.1, 1.0):             # ASSUMPTION: fraction of impact energy that removes mass
        depth = f * E_dust / (e_vap_total * rho_os)   # Eq. 12
        show(f"   coupling f={f}: eroded osmium depth  [Eq.12]", depth * 100, "cm",
             f"({depth*rho_os*A:.3g} kg)")
    n_atoms = n_H * 1e6 * A * L
    show(f"n_H={n_H}: gas atoms intercepted", n_atoms, "")
    show(f"   sputtered mass at yield 1e-2 (generous)", n_atoms * 1e-2 * M_os / N_A * 1e3, "g")
    E_gas = 0.5 * rho_gas * L * v**2 * A
    t_transit = L / v
    show(f"n_H={n_H}: gas heating, transit-averaged", E_gas / t_transit, "W")
show("transit time 10^3 ly at 0.1c", L / v / YEAR, "yr")
n_ref = 1.0
rho_dust_ref = dust_to_H * M_H * n_ref * 1e6
depth_f01 = 0.01 * 0.5 * rho_dust_ref * L * v**2 / (e_vap_total * rho_os)
depth_f1 = 0.1 * 0.5 * rho_dust_ref * L * v**2 / (e_vap_total * rho_os)
check("erosion depth f=0.01, n=1: ~0.7 cm", depth_f01 * 100, 0.7, 0.05)
check("erosion depth f=0.1, n=1: ~7 cm", depth_f1 * 100, 7.0, 0.05)
# Cross-check: Hoang et al. (2017) report ~0.5 mm dust erosion at 0.2c over N_H ~ 3e17 cm^-2.
N_H_path = 1.0 * L * 100                    # cm^-2 for n_H = 1 cm^-3
hoang_scaled = 0.5e-3 * (N_H_path / 3e17) * (0.1 / 0.2) ** 2
show("path column N_H (n_H=1)", N_H_path, "cm^-2")
show("Hoang 0.5 mm scaled linearly in N_H and v^2", hoang_scaled * 100, "cm")
check("Hoang-scaled ~40 cm", hoang_scaled * 100, 39, 0.03)

header("PAPER 1 · §5.1 Primary-brake options (Eqs. 7-10, Table 2)")
# Magsail drag in the ram limit: F = rho_i * A_eff * v^2  ->  v = v0 exp(-x / lam), lam = m_tot/(rho_i A_eff)
m_tot = 1000.0                              # kg, ASSUMPTION: probe + brake hardware
x_ion = 0.1                                 # ASSUMPTION: ionized mass fraction along a 10^3-ly path
rho_i = 1.4 * M_H * 1.0e6 * x_ion           # n_H = 1 cm^-3
x_brake = 1.0 * LY
lam = x_brake / math.log(v / 300e3)        # shed 0.1c -> 300 km/s within 1 ly
A_eff = m_tot / (rho_i * lam)              # Eq. 7
show("magsail: ion density used (n_H=1, x_ion=0.1)", rho_i, "kg/m^3")
show("magsail: e-fold length lam for 0.1c->300 km/s in 1 ly", lam / LY, "ly")
show("magsail: required effective area A_eff  [Eq.7]", A_eff, "m^2")
show("magsail: equivalent radius", math.sqrt(A_eff / math.pi) / 1e3, "km")
P0 = rho_i * A_eff * v**3
show("magsail: initial drag power rho A v^3", P0, "W")
t_brake = lam * (1 / 300e3 - 1 / v)        # Eq. 8, time from v0 to v1 with exponential law
show("magsail: braking time 0.1c -> 300 km/s  [Eq.8]", t_brake / YEAR, "yr")
E_brake = 0.5 * m_tot * v**2
L_avg = E_brake / t_brake
F_1ly = L_avg / (4 * math.pi * LY**2)
show("magsail: mean dissipated power", L_avg, "W")
show("magsail: bolometric flux at 1 ly (all power radiated)  [Eq.9]", F_1ly, "W/m^2")
show("magsail: apparent bolometric magnitude", bol_mag(F_1ly), "mag")
# narrowband worst case: all power in 1 MHz
show("magsail: spectral flux if all in 1 MHz", F_1ly / 1e6 / 1e-26 * 1e3, "mJy")
# fusion rocket, Tsiolkovsky
for ve_c in (0.03, 0.05):
    ve = ve_c * C
    R = math.exp(v / ve)
    m_prop = (R - 1) * 122
    E_ex = 0.5 * m_prop * ve**2
    show(f"fusion v_e={ve_c}c: mass ratio exp(dv/v_e)  [Eq.10]", R, "")
    show(f"   propellant for 122 kg payload", m_prop, "kg")
    burn = 10 * YEAR
    show(f"   exhaust power over 10-yr burn", E_ex / burn, "W")
    show(f"   bolometric magnitude at 1 ly (all radiated)", bol_mag(E_ex / burn / (4*math.pi*LY**2)), "mag")
    show(f"   bolometric magnitude at 1000 AU", bol_mag(E_ex / burn / (4*math.pi*(1000*AU)**2)), "mag")
# beamed deceleration from the origin: diffraction
lam_laser = 1.0e-6
spot = 1.0e3
D_ap = 2.44 * lam_laser * L / spot
show("beamed from origin: aperture for 1 km spot at 10^3 ly (1 um)", D_ap, "m",
     f"(= {D_ap/AU:.3g} AU)")
show("whole-probe KE dissipated over 150 yr at 1 ly, magnitude",
     bol_mag(KE_rel / (150 * YEAR) / (4 * math.pi * LY**2)), "mag")
check("magsail bolometric mag ~ 44", bol_mag(F_1ly), 44, 0.03)

header("PAPER 1 · §5.6 Energy and siting (Eqs. 13-14) — figures mirror canon.js")
N_minds = 8e9
N_bio = 0.1 * N_minds
N_dig = 0.9 * N_minds
P_base = show("load at 20 W/unit", N_minds * 20, "W")
P_load = show("load at 100 W/unit (3x, life support)", N_minds * 100, "W")
check("800 GW", P_load, 8e11, 0.001)
sahara_m2 = 9.2e12                          # canon.js saharaAreaM2
yield_w = 25.0                              # canon.js saharaYieldWPerM2 (250 W/m2 x 10%)
cap = show("full-Sahara capacity  [Eq.13]", sahara_m2 * yield_w, "W")
check("230 TW", cap, 2.3e14, 0.001)
area = P_load / yield_w
show("array area for 800 GW", area / 1e6, "km^2")
check("32,000 km2", area / 1e6, 32000, 0.001)
show("fraction of Sahara", area / sahara_m2 * 100, "%")
margin = show("margin cap / load", cap / P_load, "x")
check("290x", margin, 290, 0.01)
E_L = 3e-21                                 # J/op, canon.js landauerJ (rounded kT ln2)
show("kT ln2 at 300 K  [Eq.14 floor]", landauer(300), "J")
show("kT ln2 at 310 K", landauer(310), "J")
show("break-even ops/s vs 20 W", 20 / E_L, "ops/s", f"(10^{math.log10(20/E_L):.2f})")
for lvl, ops in (("spiking network", 1e18), ("electrophysiology", 1e22), ("metabolome", 1e25),
                 ("proteome", 1e26), ("protein-complex states", 1e27),
                 ("complex distribution", 1e30), ("single-molecule stochastic", 1e43)):
    pm = ops * E_L
    show(f"per-mind power at Landauer, {lvl} ({ops:.0e})", pm, "W",
         f"all digital = {pm*N_dig/cap:.3g} Saharas")
check("metabolome 30 kW", 1e25 * E_L, 3e4, 0.001)
check("all-digital metabolome 216 TW", 1e25 * E_L * N_dig, 2.16e14, 0.001)
check("proteome ~9 Saharas", 1e26 * E_L * N_dig / cap, 9.4, 0.02)
check("protein complexes ~90 Saharas", 1e27 * E_L * N_dig / cap, 94, 0.02)
earth_intercept = 1361 * math.pi * 6.371e6**2
show("solar flux intercepted by Earth", earth_intercept, "W")
show("1e43 level vs Earth intercept", 1e43 * E_L / earth_intercept, "x")
# mixes
for frac in (0.01, 0.10, 1.0):
    surcharge = frac * N_dig * (1e25 * E_L - 100)
    total = P_load + surcharge
    show(f"metabolome fraction {frac:.0%}: total draw", total, "W", f"margin {cap/total:.3g}x")
check("1% mix margin ~78x", cap / (P_load + 0.01 * N_dig * (3e4 - 100)), 78, 0.02)
check("10% mix margin ~10x", cap / (P_load + 0.10 * N_dig * (3e4 - 100)), 10, 0.05)

header("PAPER 1 · §5.6 Sensitivity: fidelity x energy per op (Table 3)")
jop = [("kT ln2 (300 K)", E_L), ("1e2 x Landauer", 1e2 * E_L), ("1e4 x Landauer", 1e4 * E_L),
       ("CMOS switch 1e-15", 1e-15)]
fids = [1e18, 1e20, 1e22, 1e25, 1e26, 1e27]
ROWS.append("  digital-population power (7.2e9 minds) as fraction of the 230 TW cap")
ROWS.append("  ops/s/mind   " + "".join(f"{n:>20s}" for n, _ in jop))
for f_ops in fids:
    cells = []
    for _, e in jop:
        frac = N_dig * f_ops * e / cap
        cells.append(f"{frac:20.3g}")
    ROWS.append(f"  {f_ops:10.0e}  " + "".join(cells))
check("table: 1e22 at 1e4xL ~ 9.4 caps", N_dig * 1e22 * 1e4 * E_L / cap, 9.4, 0.02)

header("PAPER 1 · §5.6 Waste heat and storage (Eqs. 15-16)")
G_surf = 250.0                              # W/m2, 24-h mean surface irradiance (scenario)
d_albedo = 0.25                             # ASSUMPTION: desert ~0.35 -> PV array ~0.10
q_extra = d_albedo * G_surf
show("extra absorbed flux over array  [Eq.15]", q_extra, "W/m^2")
show("extra absorbed power over 32,000 km^2", q_extra * area, "W")
night_frac = 14 / 24                        # ASSUMPTION: share of load served from storage
eta_rt = 0.85                               # ASSUMPTION: round-trip storage efficiency
E_store = P_load * 14 * 3600
show("nightly storage, 14 h x 800 GW", E_store / 3.6e15, "TWh")
gen_factor = (1 - night_frac) + night_frac / eta_rt   # Eq. 16
show("generation needed per unit load", gen_factor, "x")
show("margin after storage losses", margin / gen_factor, "x")
check("margin after storage ~260x", margin / gen_factor, 262, 0.02)

header("PAPER 1 · §5.7 Latency budget (Eq. 17, Table 4)")
n_g = 1.4682                                # group index, standard SMF
v_f = C / n_g
show("speed in fibre c/n_g", v_f, "m/s")
for name, dist in (("Variant A 100 km", 100e3), ("Variant B 10,000 km", 1.0e7)):
    show(f"{name}: one-way vacuum", dist / C * 1e3, "ms")
    show(f"{name}: one-way fibre", dist / v_f * 1e3, "ms")
    show(f"{name}: round-trip fibre", 2 * dist / v_f * 1e3, "ms")
show("serialization 1500 B at 100 Gbit/s", 1500 * 8 / 100e9 * 1e6, "us")
check("Variant A vacuum 0.33 ms", 100e3 / C * 1e3, 0.33, 0.02)
check("Variant B fibre ~49 ms", 1e7 / v_f * 1e3, 49, 0.02)

header("PAPER 1 · §5.8 Longevity arc")
for name, x in (("New Tripoli", 50), ("New Ganymede", 100), ("New Pluto", 5e4),
                ("New Centauri", 1e6), ("New Andromeda", 1e9)):
    show(f"{name} {x:g}x: wall-clock years to spend 122 subjective yr", 122 / x, "yr")
check("122/50 = 2.44", 122 / 50, 2.44, 0.001)

# ============================================================ PAPER 2
header("PAPER 2 · §1 Heat wall: link budget")
q_wall = 40e-3 * 1e4                        # W/m^2 (40 mW/cm^2, Wolf)
patch = 50e-6 ** 2
P_node = show("power share of a 50x50 um patch at 40 mW/cm^2", q_wall * patch * 1e6, "uW")
show("energy per bit at 1e5 bit/s", P_node * 1e-6 / 1e5 * 1e12, "pJ/bit")
check("~10 pJ/bit", P_node * 1e-6 / 1e5 * 1e12, 10, 0.01)
show("mote 500 uW over (100 um)^2", 500e-6 / (100e-4) ** 2, "W/cm^2")
show("area per 500-uW mote at 40 mW/cm^2", 500e-6 / 40e-3 * 100, "mm^2")
check("1.25 mm2 per mote", 500e-6 / 40e-3 * 100, 1.25, 0.001)
show("neurons / N1 channels", 8.6e10 / 1024, "x")

header("PAPER 2 · §1.1 Pennes bioheat model (Eqs. 1-4)")
# Tissue parameters: IT'IS Foundation database v5.0 (2025), doi:10.13099/VIP21000-05-0
rho_b, c_b = 1049.75, 3617.0                # blood density (kg/m3), specific heat (J/kg/K)
TISSUES = {                                 # name: (k W/m/K, rho kg/m3, c J/kg/K, perfusion mL/min/kg)
    "whole brain": (0.513, 1045.5, 3630.0, 558.6),
    "grey matter": (0.547, 1044.5, 3695.8, 763.7),
}
PERF = {}
for name, (k_t, rho_t, c_t, perf) in TISSUES.items():
    w = perf / 1000 * rho_t / 1000 / 60     # s^-1: mL blood per mL tissue per s
    Lp = math.sqrt(k_t / (rho_b * c_b * w))  # Eq. 2
    q1 = 2.0 * k_t / Lp                     # Eq. 3, one-sided half-space: dT = q L / k
    PERF[name] = (k_t, Lp, rho_t, c_t)
    show(f"{name}: perfusion w ({perf} mL/min/kg)", w, "1/s")
    show(f"   perfusion length L = sqrt(k/(rho_b c_b w))  [Eq.2]", Lp * 1e3, "mm")
    show(f"   planar flux for dT=2 K, one-sided  [Eq.3]", q1 / 10, "mW/cm^2")
    show(f"   planar flux for dT=2 K, two-sided (embedded sheet)", 2 * q1 / 10, "mW/cm^2")
    show(f"   perfusion time constant 1/w", 1 / w, "s")
k_gm, L_gm, rho_gm, c_gm = PERF["grey matter"]
k_wb, L_wb, _, _ = PERF["whole brain"]
check("planar one-sided whole brain ~27 mW/cm2", 2 * k_wb / L_wb / 10, 27, 0.05)
check("planar one-sided grey matter ~33 mW/cm2", 2 * k_gm / L_gm / 10, 33, 0.03)
for a_um in (50.0, 62.0):
    a = a_um * 1e-6
    dT = 500e-6 / (4 * math.pi * k_gm * a * (1 + a / L_gm))   # Eq. 4, sphere in perfused medium
    show(f"sphere a={a_um:.0f} um, 500 uW, grey matter: surface dT  [Eq.4]", dT, "K")
check("mote dT ~1.45 K", 500e-6 / (4 * math.pi * k_gm * 50e-6 * (1 + 50e-6 / L_gm)), 1.45, 0.03)
alpha_gm = k_gm / (rho_gm * c_gm)
show("mote diffusion time a^2/alpha (a=50 um)", (50e-6) ** 2 / alpha_gm * 1e3, "ms")
q_arr = 4 * k_gm / L_gm                     # embedded sheet, dT = 2 K
show("array: max areal flux, embedded sheet, 2 K (grey matter)", q_arr / 10, "mW/cm^2")
show("array: min area per 500-uW mote", 500e-6 / q_arr * 1e6, "mm^2")
for R_mm in (0.5, 2.0, 10.0):
    R = R_mm * 1e-3
    R_eff = 1 / (1 / R + 1 / L_gm)          # ASSUMPTION: interpolation between disk (q R/k) and planar (q L/k)
    show(f"patch R={R_mm} mm: flux for 2 K, one-sided, R_eff=RL/(R+L)", 2.0 * k_gm / R_eff / 10, "mW/cm^2")

header("PAPER 2 · §3 Write side: charge injection (Eqs. 5-7)")
def shannon_Dmax(Q_uC, k=1.85):
    return 10 ** (k - math.log10(Q_uC))      # uC/cm^2/phase, Shannon (1992) form; k per Cogan et al. (2016)
I, pw = 100e-6, 200e-6                      # A, s: upper end of human ICMS (Hughes et al. 2021: 2-100 uA, 200 us)
for label, I_ in (("threshold ~20 uA", 20e-6), ("maximum 100 uA", 100e-6)):
    Q = I_ * pw
    show(f"{label}: charge per phase (200 us)", Q * 1e9, "nC")
    for k_ in (1.5, 1.85):
        Dmax = shannon_Dmax(Q * 1e6, k_)
        show(f"   Shannon k={k_}: D_max  [Eq.5]", Dmax, "uC/cm^2", f"min area {Q*1e6/Dmax*1e8:.0f} um^2")
Q = I * pw
for name, cic in (("Pt/PtIr (0.05-0.15)", 0.10e-3), ("AIROF/SIROF (1-5)", 1.0e-3), ("SIROF upper (5)", 5.0e-3), ("PEDOT (15)", 15e-3)):
    amin = Q / cic                          # cm^2, Eq. 6; CIC from Cogan (2008) Table 2, mC/cm^2
    show(f"{name}: min area for 20 nC  [Eq.6]", amin * 1e8, "um^2",
         f"(disc diameter {2*math.sqrt(amin*1e8/math.pi):.0f} um)")
check("SIROF 1 mC/cm2 min area 2000 um2", Q / 1.0e-3 * 1e8, 2000, 0.001)
V_drive = 1.5                               # V, ASSUMPTION: electrode drive; 1.5 V is the disable limit in Hughes 2021
f_stim = 100.0                              # Hz
P_ch = 2 * Q * V_drive * f_stim             # Eq. 7, biphasic, upper bound
show("write power per channel, 20 nC x 1.5 V x 2 x 100 Hz  [Eq.7]", P_ch * 1e6, "uW")
show("Neuropixels 1.0 read power per channel (17.5 mW / 384)", 17.5e-3 / 384 * 1e6, "uW")
V_supply = 10.0                             # V, ASSUMPTION: stimulator compliance supply for ~100 kOhm microelectrodes
P_ch_supply = 2 * Q * V_supply * f_stim
show("write power per channel from a 10 V supply  [Eq.7]", P_ch_supply * 1e6, "uW")
for n_ch in (1e5, 1e6, 1e7):
    show(f"{n_ch:.0e} write channels, 10 V supply: areal load", n_ch * P_ch_supply / (2 * 973.0) * 1e3, "mW/cm^2")
check("1e6 ch at 10 V ~21 mW/cm2", 1e6 * P_ch_supply / (2 * 973.0) * 1e3, 20.6, 0.03)
cortex_cm2 = 2 * 973.0                      # Van Essen et al. (2012): 973 cm^2 per hemisphere
for n_ch in (1e4, 1e6, 1e7, 1e8):
    show(f"{n_ch:.0e} write channels: areal load over cortex", n_ch * P_ch / cortex_cm2 * 1e3, "mW/cm^2")
check("1e6 write ch ~3 mW/cm2", 1e6 * P_ch / cortex_cm2 * 1e3, 3.1, 0.03)

header("PAPER 2 · §4 pJ/bit landscape")
show("Table 3 [C] Ghanbari 2019: 37.7 uW / 35 kbit/s", 37.7e-6 / 35e3 * 1e12, "pJ/bit")
borton_W = 0.200 * 3.7 / 7.0                # 200 mAh x 3.7 V (ASSUMPTION) over 7 h
show("Table 3 [C] Borton 2013: system power (200 mAh, 3.7 V, 7 h)", borton_W * 1e3, "mW")
show("Table 3 [C] Borton 2013: / 24 Mbit/s", borton_W / 24e6 * 1e12, "pJ/bit")
show("Table 3 [C] Lee S 2018 MOTE: 1 uW / 20 kS/s", 1e-6 / 20e3 * 1e12, "pJ/sample")
show("Table 3 [C] Yu 2024 ME: 0.45 uW / 17.73 kbit/s", 0.45e-6 / 17.73e3 * 1e12, "pJ/bit")
check("Borton ~4,400 pJ/bit", borton_W / 24e6 * 1e12, 4400, 0.02)
check("Yu ME ~25 pJ/bit", 0.45e-6 / 17.73e3 * 1e12, 25, 0.03)
show("12 pJ / kT ln2 (310 K)", 12e-12 / landauer(310), "x", f"(10^{math.log10(12e-12/landauer(310)):.2f})")
check("9.6 orders", math.log10(12e-12 / landauer(310)), 9.6, 0.01)
show("BP-QBC 0.52 uW at 10 kbit/s average", 0.52e-6 / 10e3 * 1e12, "pJ/bit")
check("52 pJ/bit", 0.52e-6 / 10e3 * 1e12, 52, 0.001)
show("52 / 12", 52 / 12, "x")
show("835 / 12", 835 / 12, "x")

# ----------------------------------------------------------------- output
def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    print(__doc__.strip().splitlines()[0])
    for r in ROWS:
        print(r)
    if "--check" in sys.argv:
        print("\nCHECKS against figures quoted in the papers")
        bad = 0
        for label, got, want, tol in CHECKS:
            ok = abs(got - want) <= tol * abs(want)
            bad += not ok
            print(f"  [{'ok' if ok else 'FAIL'}] {label:<42s} computed {got:.4g}  quoted {want:.4g}")
        print(f"\n{len(CHECKS) - bad}/{len(CHECKS)} checks pass")
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
