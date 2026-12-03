# ENGR856 – Nanoscale Circuits and Systems

This repository contains the RRAM latch design, simulation files, and analysis developed for ENGR856: Nanoscale Circuits and Systems.

The project focuses on designing, simulating, and improving an RRAM-based latch using a 28 nm technology model.

## Project Status

The designs are currently being evaluated through circuit simulations and parameter sweeps.

- `rram_latch_28nm_1.sp` – Original RRAM latch design
- `rram_latch_28nm_2.sp` – Improved and current best design
- `rram.va` – Verilog-A RRAM device model
- `sweep_results.csv` – Parameter-sweep simulation results
- `sweep_sizes.py` – Python script used to analyze design parameters

The `_2` design is currently the preferred version based on the simulation results obtained so far. Additional optimization and validation may still be required.

## Repository Structure

```text
ENGR856_NANOSCALE-CIRCUITS-SYSTEMS/
├── README.md
├── RRAM/
│   ├── rram.va
│   ├── rram_latch_28nm_1.sp
│   ├── rram_latch_28nm_2.sp
│   ├── sweep_results.csv
│   └── sweep_sizes.py
└── initial_design_files/
    └── Original files provided for the project
