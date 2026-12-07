# ENGR856 – Nanoscale Circuits and Systems

This repository contains the RRAM latch design, HSPICE simulation files, Python parameter-sweep script, waveform results, and project documentation developed for ENGR856: Nanoscale Circuits and Systems.

The project focuses on designing, simulating, and optimizing a non-volatile RRAM-based latch using a CMOS technology model.

## Project Objectives

The main objectives of this project are to:

- Simulate the provided RRAM latch design
- Verify the write and read operations
- Optimize the write-driver transistor sizes
- Reduce circuit area
- Reduce leakage and total power
- Improve sensing delay
- Confirm that the optimized design maintains reliable RRAM switching

## Project Status

The baseline and optimized latch designs were simulated using HSPICE.

A Python script performed a systematic transistor-size sweep by testing different width combinations for the four write-driver transistors, M1–M4.

The sweep tested:

```text
3 values for M1
3 values for M2
3 values for M3
3 values for M4

Total combinations = 3^4 = 81
