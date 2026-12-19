"""
RRAM Latch Transistor-Size Sweep

Arthur Wang, Dharini Nareshbhai Patel, Eriberto Salgado

Course: ENGR856 - NANOSCALE CIRCUITS & SYSTEMS

Description:
This script tests different width combinations for the four write-driver
transistors in the RRAM latch. Each combination is inserted into an HSPICE
netlist, simulated, and checked to make sure the RRAM reaches both its
low- and high-resistance states. Successful designs are compared using
write-driver area, leakage power, write power, read power, total power,
and sense delay. The results are saved in sweep_results.csv.
"""

import csv
import itertools
import os
import re
import subprocess


# Input netlist and output folder.
BASE_FILE = "rram_latch_28nm_Baseline.sp"
RUN_DIR = "sweep_runs"


# Width values to test for each write-driver transistor, in micrometers.
# Three values per transistor produce 3^4 = 81 total combinations.
WIDTHS = {
    "M1": [1.0, 1.5, 2.0],
    "M2": [0.5, 0.75, 1.0],
    "M3": [2.0, 3.0, 4.0],
    "M4": [1.0, 1.5, 2.0],
}


# Keep all generated netlists, HSPICE listings, and waveform files together.
os.makedirs(RUN_DIR, exist_ok=True)

with open(BASE_FILE, "r") as file:
    base_text = file.read()

results = []


def read_measurement(text, name):
    """Read one HSPICE .MEASURE result from a .lis file."""

    pattern = rf"(?im)^\s*{name}\s*=\s*([-+0-9.eEdD]+)"
    match = re.search(pattern, text)

    if not match:
        return None

    value = match.group(1)
    value = value.replace("D", "E").replace("d", "e")
    return float(value)


# Test every possible combination of M1, M2, M3, and M4 widths.
for m1, m2, m3, m4 in itertools.product(
    WIDTHS["M1"],
    WIDTHS["M2"],
    WIDTHS["M3"],
    WIDTHS["M4"],
):
    values = {
        "M1": m1,
        "M2": m2,
        "M3": m3,
        "M4": m4,
    }

    # Start each run from the original baseline netlist.
    netlist_text = base_text

    # Replace only the widths of the four write-driver transistors.
    # Transistor lengths and all other circuit parameters stay unchanged.
    for device, width in values.items():
        pattern = rf"(?m)^(\s*x{device}\b.*?\bw=)[0-9.]+u"
        replacement = rf"\g<1>{width}u"
        netlist_text = re.sub(pattern, replacement, netlist_text)

    # Add measurements needed to evaluate each candidate design.
    # rlow and rhigh verify that both RRAM resistance states are reached.
    # The power measurements are used for the final comparison.
    measurements = """
*** sweep measurements
.MEASURE TRAN rlow   MIN V(X1.R_out) FROM=0n TO=300n
.MEASURE TRAN rhigh  MAX V(X1.R_out) FROM=0n TO=300n
.MEASURE TRAN pwrite AVG power FROM=5n TO=15n
.MEASURE TRAN pread  AVG power FROM=20n TO=30n
.MEASURE TRAN ptotal AVG power FROM=0n TO=300n
"""

    # Add the sweep measurements immediately before .end.
    end_position = netlist_text.lower().rfind(".end")
    if end_position == -1:
        raise RuntimeError("Could not find .end in the netlist.")

    netlist_text = (
        netlist_text[:end_position]
        + measurements
        + "\n"
        + netlist_text[end_position:]
    )

    # Create a readable name for each generated netlist and output set.
    tag = (
        f"M1_{m1}_M2_{m2}_M3_{m3}_M4_{m4}"
        .replace(".", "p")
    )

    netlist_file = os.path.join(RUN_DIR, tag + ".sp")
    output_prefix = os.path.join(RUN_DIR, tag)

    with open(netlist_file, "w") as file:
        file.write(netlist_text)

    print(f"Running {tag}")

    # Run HSPICE using the Synopsys environment loaded in the terminal.
    subprocess.run(
        ["hspice", "-i", netlist_file, "-o", output_prefix],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    lis_file = output_prefix + ".lis"
    if not os.path.exists(lis_file):
        print(f"No HSPICE listing found for {tag}")
        continue

    with open(lis_file, "r", errors="ignore") as file:
        listing = file.read()

    # Read measurements from the HSPICE listing file.
    rlow = read_measurement(listing, "rlow")
    rhigh = read_measurement(listing, "rhigh")
    pleak = read_measurement(listing, "pleak")
    pwrite = read_measurement(listing, "pwrite")
    pread = read_measurement(listing, "pread")
    ptotal = read_measurement(listing, "ptotal")
    tsense = read_measurement(listing, "tsense")

    # Calculate write-driver area using Area = W x L.
    # All four write-driver transistors use L = 0.26 um.
    area = 0.26 * (m1 + m2 + m3 + m4)

    # A candidate is successful if HSPICE completes and the RRAM reaches
    # both resistance states observed in the working simulations.
    successful = (
        "job concluded" in listing.lower()
        and rlow is not None
        and rhigh is not None
        and rlow < 1.0e6
        and rhigh > 2.0e6
    )

    results.append(
        {
            "successful": successful,
            "area_um2": area,
            "pleak_W": pleak,
            "pwrite_W": pwrite,
            "pread_W": pread,
            "ptotal_W": ptotal,
            "tsense_s": tsense,
            "rlow_ohm": rlow,
            "rhigh_ohm": rhigh,
            "M1_um": m1,
            "M2_um": m2,
            "M3_um": m3,
            "M4_um": m4,
            "output_file": output_prefix,
        }
    )


# Save every tested combination in a CSV file that can be opened in Excel.
if results:
    with open("sweep_results.csv", "w", newline="") as file:
        fieldnames = list(results[0].keys())
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


# Keep only successful designs for the final ranking.
successful_results = [
    row for row in results
    if row["successful"]
]


# Rank first by minimum area, then use total power as a tie-breaker.
successful_results.sort(
    key=lambda row: (
        row["area_um2"],
        row["ptotal_W"]
        if row["ptotal_W"] is not None
        else float("inf"),
    )
)


print("\nBest successful combinations:")
print(
    "Area   "
    "Pleak(W)   "
    "Pwrite(W)   "
    "Pread(W)   "
    "Ptotal(W)   "
    "Tsense(s)   "
    "Rlow(ohm)   "
    "Rhigh(ohm)   "
    "M1   M2   M3   M4"
)


# Print the ten best successful candidates for quick review.
for row in successful_results[:10]:
    print(
        f"{row['area_um2']:<7.3f}"
        f"{str(row['pleak_W']):<12}"
        f"{str(row['pwrite_W']):<13}"
        f"{str(row['pread_W']):<12}"
        f"{str(row['ptotal_W']):<13}"
        f"{str(row['tsense_s']):<13}"
        f"{str(row['rlow_ohm']):<12}"
        f"{str(row['rhigh_ohm']):<13}"
        f"{row['M1_um']:<5}"
        f"{row['M2_um']:<5}"
        f"{row['M3_um']:<5}"
        f"{row['M4_um']:<5}"
    )


print()
print(f"Successful runs: {len(successful_results)} / {len(results)}")
print("Full results saved to sweep_results.csv")
print(f"All simulation files saved in: {RUN_DIR}/")
