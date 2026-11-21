# Design and Sizing of an HVAC System for a Residential Building

Complete HVAC design for a 104 m² single-storey apartment in Padova, Italy (climatic zone E):
heating and cooling loads, domestic hot water (DHW) storage, a radiant floor system to EN 1264,
and the selection of an air-to-water heat pump.

Individual project for **Heating, Ventilation and Air Conditioning Systems** (INQ0091662),
M.Sc. Energy Engineering, University of Padova. Instructors: Prof. Michele De Carli, Eng. Marco Marigo.

📄 **Full report:** [`report/HVAC-Design-Report_Kaleb-Kassa-Lafebo.pdf`](report/HVAC-Design-Report_Kaleb-Kassa-Lafebo.pdf)

![Floor plan of the apartment](report/latex/Floorplan.png)

## Key results

| Quantity | Result | Method |
|---|---|---|
| Peak heating load (−5 °C outdoor, 20 °C indoor) | **2.51 kW** (≈ 24 W/m²) | Steady-state transmission + ventilation, room by room |
| Seasonal heating demand | **5,743 kWh/yr** (55.3 kWh/m²·yr) | Degree-days, HDD = 2383 |
| DHW storage and coil power | **174 L**, **5.08 kW** | Two-phase storage balance (pre-heating + supply) |
| Annual DHW demand | **1,883 kWh/yr** (18.1 kWh/m²·yr) | UNI/TS 11300-2 |
| Peak cooling load (39 °C outdoor, 26 °C indoor) | **3.28 kW** at 12:00 | Carrier method, 24-hour profile |
| Radiant floor | 1 circuit per room, 35 °C / 15 °C supply, max. winter floor 22.9 °C | EN 1264 |
| Heat pump | **Vaillant aroTHERM plus VWL 55/6 A** (R290, monobloc) | DHW-priority sizing vs. additive sizing |

## What the project covers

1. **Building and climate data**: six thermal zones, envelope U-values for a 2005 building, Padova design conditions (D.P.R. 412/93, zone E).
2. **Peak heating load**: transmission and ventilation losses per room, verified against a single-zone model of the whole dwelling (identical total, confirming adiabatic internal walls).
3. **Seasonal heating demand**: degree-days method; 55 kWh/m²·yr, under the 60 kWh/m²·yr target.
4. **Domestic hot water**: indirect storage with an immersed coil; a 174 L tank at 60 °C covers a 332 L peak demand at 40 °C through mixing.
5. **Cooling load (Carrier method)**: opaque walls, windows, solar gains, internal gains and infiltration, hour by hour. Room peaks do not coincide, so the building peak (3.28 kW) is below the sum of room peaks (3.43 kW).
6. **Radiant floor (EN 1264)**: pipe pitch chosen per room, mass flows, circuit lengths and pressure drops; identifies the bathroom dew-point risk in cooling mode and how to mitigate it.
7. **Heat pump selection**: compares *additive* sizing (heating + DHW, 8.47 kW) with *DHW-priority* sizing (max of the two, 5.61 kW), with bivalent-point analysis of candidate units. DHW priority avoids a machine more than 3× oversized for the space-heating load.
8. **Hydraulic schematic**: heat pump, 3-way diverter valve, DHW tank, buffer tank and radiant manifold; operating modes for heating, DHW and cooling.

## Repository structure

```
├── report/
│   ├── HVAC-Design-Report_Kaleb-Kassa-Lafebo.pdf   final report (35 pages)
│   └── latex/                                       LaTeX source (main.tex, figures, logos)
├── calculations/
│   └── hvac-design-calculations.xlsx                all calculation sheets (see below)
├── tools/
│   ├── dhw_sizing_tool.py                           interactive DHW sizing tool (Python GUI)
│   └── requirements.txt
├── drawings/
│   └── floor-plan.dwg                               AutoCAD drawing of the apartment
└── references/
    └── manufacturer-datasheets/                     heat pump documentation used for selection
```

### Calculation workbook

`calculations/hvac-design-calculations.xlsx` contains one sheet per design step:
heating peak load and net energy, DHW sizing, cooling peak load, radiant floor sizing for each of the six rooms,
radiant floor summary, and heat pump selection and sizing.

## DHW sizing tool

A small desktop application that solves the storage-tank energy balance for any set of design inputs and plots the
tank temperature during the pre-heating and supply phases. It returns the required coil power, the storage volume
and the heat losses, with or without losses considered.

```bash
python -m pip install -r tools/requirements.txt
python tools/dhw_sizing_tool.py
```

Requires Python 3 with Tkinter (included in the standard Windows and macOS installers).

## Standards and methods

- D.P.R. 412/93: Italian climatic zones and design conditions
- D.Lgs. 192/2005: envelope thermal transmittance references
- UNI/TS 11300-2: DHW energy demand
- EN 1264: water-based surface-embedded heating and cooling systems
- Carrier method: dynamic cooling load with storage and attenuation factors

## Author

**Kaleb Kassa Lafebo**, M.Sc. Energy Engineering, University of Padova.
[LinkedIn](https://www.linkedin.com/in/kaleb-kassa) · [GitHub](https://github.com/Kaleb-kass)

© 2026 Kaleb Kassa Lafebo. Report and calculations are shared for reference; please contact the author before reuse.
Manufacturer documents in `references/` remain the property of their respective owners.
