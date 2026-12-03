import csv
import itertools
import os
import re
import subprocess


BASE_FILE = "rram_latch_28nm_1.sp"
RUN_DIR = "sweep_runs"

# Width values to test, in micrometers.
WIDTHS = {
    "M1": [1.0, 1.5, 2.0],
    "M2": [0.5, 0.75, 1.0],
    "M3": [2.0, 3.0, 4.0],
    "M4": [1.0, 1.5, 2.0],
}

os.makedirs(RUN_DIR, exist_ok=True)

with open(BASE_FILE, "r") as file:
    base_text = file.read()

results = []


def read_measurement(text, name):
    pattern = rf"(?im)^\s*{name}\s*=\s*([-+0-9.eEdD]+)"
    match = re.search(pattern, text)
    if not match:
        return None
    return float(match.group(1).replace("D", "E").replace("d", "e"))


for m1, m2, m3, m4 in itertools.product(
    WIDTHS["M1"], WIDTHS["M2"], WIDTHS["M3"], WIDTHS["M4"]
):
    values = {"M1": m1, "M2": m2, "M3": m3, "M4": m4}
    netlist_text = base_text

    # Replace only the widths of the four write-driver transistors.
    for device, width in values.items():
        pattern = rf"(?m)^(\s*x{device}\b.*?\bw=)[0-9.]+u"
        netlist_text = re.sub(pattern, rf"\g<1>{width}u", netlist_text)

    # Add resistance measurements for checking whether both RRAM states work.
    measurements = (
        ".MEASURE TRAN rlow  MIN V(X1.R_out) FROM=0n TO=300n\n"
        ".MEASURE TRAN rhigh MAX V(X1.R_out) FROM=0n TO=300n\n"
    )
    netlist_text = netlist_text.replace(".end", measurements + ".end")

    tag = f"M1_{m1}_M2_{m2}_M3_{m3}_M4_{m4}".replace(".", "p")
    netlist_file = os.path.join(RUN_DIR, tag + ".sp")
    output_prefix = os.path.join(RUN_DIR, tag)

    with open(netlist_file, "w") as file:
        file.write(netlist_text)

    subprocess.run(
        ["hspice", "-i", netlist_file, "-o", output_prefix],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    lis_file = output_prefix + ".lis"
    if not os.path.exists(lis_file):
        continue

    with open(lis_file, "r", errors="ignore") as file:
        listing = file.read()

    rlow = read_measurement(listing, "rlow")
    rhigh = read_measurement(listing, "rhigh")
    pleak = read_measurement(listing, "pleak")
    tsense = read_measurement(listing, "tsense")

    # Write-driver area, since all four devices use L = 0.26 um.
    area = 0.26 * (m1 + m2 + m3 + m4)

    # These limits match the resistance range seen in the current plots.
    successful = (
        "job concluded" in listing.lower()
        and rlow is not None
        and rhigh is not None
        and rlow < 1.0e6
        and rhigh > 2.0e6
    )

    results.append({
        "successful": successful,
        "area_um2": area,
        "pleak": pleak,
        "tsense": tsense,
        "rlow": rlow,
        "rhigh": rhigh,
        "M1": m1,
        "M2": m2,
        "M3": m3,
        "M4": m4,
    })


with open("sweep_results.csv", "w", newline="") as file:
    fieldnames = list(results[0].keys()) if results else []
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    if fieldnames:
        writer.writeheader()
        writer.writerows(results)

successful_results = [row for row in results if row["successful"]]
successful_results.sort(
    key=lambda row: (
        row["area_um2"],
        row["pleak"] if row["pleak"] is not None else float("inf"),
    )
)

print("\nBest successful combinations:")
print("Area    Pleak       Tsense      Rlow        Rhigh       M1   M2   M3   M4")

for row in successful_results[:10]:
    print(
        f"{row['area_um2']:<7.3f} "
        f"{str(row['pleak']):<11} "
        f"{str(row['tsense']):<11} "
        f"{row['rlow']:<11.3g} "
        f"{row['rhigh']:<11.3g} "
        f"{row['M1']:<4} {row['M2']:<4} {row['M3']:<4} {row['M4']:<4}"
    )

print(f"\nSuccessful runs: {len(successful_results)} / {len(results)}")
print("Full results saved to sweep_results.csv")
