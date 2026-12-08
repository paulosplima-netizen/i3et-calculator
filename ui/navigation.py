"""Menus and shortcuts (docs/06, section 3).

Four menus plus global access. Each screen has one menu of origin; the other
ways in are shortcuts (`st.page_link`). Only delivered screens are listed.
T18 (Vehicle life) replaces the 0.9.0 Results screen and the 0.11 Vehicle life screen (20/11/2026).
"""

from __future__ import annotations

import streamlit as st
from streamlit.errors import StreamlitPageNotFoundError

#: (key, file, title, icon)
SCREENS = {
    "T01": ("pages/T01_Home.py", "Home", "🏠"),
    "T02": ("pages/T02_Vehicle_picker.py", "Vehicle picker", "🔎"),
    "T03": ("pages/T03_Project_configuration.py", "Project Configuration", "🧭"),
    "T04": ("pages/T04_Selected_parameters.py", "Selected Parameters", "🎚"),
    "T10": ("pages/T10_Vehicle_parameters.py", "Vehicle parameters", "🔧"),
    "T11": ("pages/T11_Default_parameters.py", "Default parameters", "📐"),
    "T41": ("pages/T41_Validate_and_freeze.py", "Validate and Freeze Inputs", "❄"),
    "T05": ("pages/T05_Dashboard.py", "Dashboard", "📊"),
    "T06": ("pages/T06_Multiple_projects.py", "Multiple Projects", "🗂"),
    "T18": ("pages/T18_Vehicle_life.py", "Vehicle life", "♻"),
    "T16": ("pages/T16_Maintenance.py", "Maintenance", "🛠"),
    "T17": ("pages/T17_End_of_life.py", "End of life", "🗑"),
    "T38": ("pages/T38_Mass_validation.py", "Mass validation", "⚖"),
    "T09": ("pages/T09_Market_vehicles.py", "Market Vehicles", "🚗"),
    "T12": ("pages/T12_Subsystems.py", "Subsystems", "🧩"),
    "T13": ("pages/T13_Mass_parameters.py", "Mass parameters", "📏"),
    "T14": ("pages/T14_Materials_recipes.py", "Materials and recipes", "🧱"),
    "T46": ("pages/T46_Battery_assembly.py", "Battery and assembly", "🔋"),
    "T15": ("pages/T15_Emission_factors.py", "Emission factors", "🏭"),
    "T07": ("pages/T07_Equations_and_glossary.py", "Equations & glossary", "📖"),
    "T08": ("pages/T08_Export.py", "Export", "📤"),
    "T47": ("pages/T47_Display_format.py", "Display format", "🔢"),
    "T48": ("pages/T48_Parameter_review.py", "Parameter review", "🔍"),
    "T39": ("pages/T39_PBEV_import.py", "PBEV INMETRO import", "⛽"),
    "T40": ("pages/T40_FENABRAVE_import.py", "FENABRAVE import", "📥"),
    "T42": ("pages/T42_Weighted_references.py", "Concept vehicles and weighted references", "⚖"),
    # B3 (0.13): energia e dimensionamento (M3)
    "T19": ("pages/T19_Test_cycles.py", "Test cycles", "🛣"),
    "T20": ("pages/T20_Performance_parameters.py", "Performance parameters", "⚙"),
    "T21": ("pages/T21_Powertrain_architecture.py", "Powertrain architecture", "🔌"),
    "T22": ("pages/T22_Energy_results.py", "Energy results", "⚡"),
    "T23": ("pages/T23_Power_sizing.py", "Power sizing", "🏎"),
    "T24": ("pages/T24_Battery_sizing.py", "Battery sizing", "🔋"),
    "T25": ("pages/T25_Equalization.py", "Equalization", "🔁"),
    "T44": ("pages/T44_Autonomy_sweep.py", "Autonomy sweep", "📈"),
    # B4 (0.14): fase de uso e ciclo de vida (M4)
    "T26": ("pages/T26_Fuels_blends.py", "Fuels and blends", "⛽"),
    "T27": ("pages/T27_Fuel_emission_factors.py", "Fuel emission factors", "🌫"),
    "T28": ("pages/T28_Daily_distance_utility_factor.py", "Daily distance & utility factor",
            "🗓"),
    "T29": ("pages/T29_Load_point_shifting.py", "Load point shifting", "🔧"),
    "T30": ("pages/T30_Battery_degradation.py", "Battery degradation", "🪫"),
    "T31": ("pages/T31_Use_phase_life_cycle.py", "Use phase & life cycle", "🌍"),
    # B5 (0.15): redução de massa (M5)
    "T32": ("pages/T32_Lightweighting.py", "Lightweighting", "🪶"),
    "T33": ("pages/T33_Lightweight_materials.py", "Lightweight materials", "🧱"),
    # B6 (0.16): custo de ciclo de vida (M6)
    "T34": ("pages/T34_Life_cycle_cost_parameters.py", "Life-cycle cost parameters", "💲"),
    "T35": ("pages/T35_Life_cycle_cost.py", "Life-cycle cost", "💰"),
    "T45": ("pages/T45_Abatement_cost.py", "Abatement cost", "📉"),
    # E1 (0.17): sensibilidade
    "T36": ("pages/T36_Sensitivity.py", "Sensitivity", "🎚"),
}

MENUS = {
    "Home": ["T01", "T02", "T03"],
    "Analysis Parameters Setup": ["T04", "T10", "T11", "T16", "T17", "T38", "T28", "T32",
                                  "T34", "T41"],
    "Results": ["T05", "T06", "T18", "T22", "T23", "T24", "T25", "T44", "T31", "T35",
                "T45", "T36"],
    "Auxiliary Data": ["T09", "T12", "T13", "T14", "T15", "T46", "T48", "T39", "T40", "T42",
                       "T19", "T20", "T21", "T26", "T27", "T29", "T30", "T33"],
    "Help and export": ["T07", "T08", "T47"],
}


def pages() -> dict[str, list]:
    out = {}
    for menu, keys in MENUS.items():
        out[menu] = [st.Page(SCREENS[k][0], title=f"{k} · {SCREENS[k][1]}", icon=SCREENS[k][2],
                             default=(k == "T01")) for k in keys]
    return out


def link(key: str, label: str | None = None) -> None:
    """A shortcut to another screen."""
    path, title, icon = SCREENS[key]
    text = label or f"{key} · {title}"
    try:
        st.page_link(path, label=text, icon=icon)
    except StreamlitPageNotFoundError:
        # Fora do app.py (um teste que abre a pagina sozinha) nao ha registro de paginas.
        st.caption(f"→ {text}")
