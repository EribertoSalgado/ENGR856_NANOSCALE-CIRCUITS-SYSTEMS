# Presentation code snapshot:
# This file shows the Python sweep used to vary M1-M4, run HSPICE, and compare
# area, power, resistance states, and sense delay for the RRAM latch.
# Width values tested for the four write-driver transistors

WIDTHS = {
    "M1": [1.0, 1.5, 2.0],
    "M2": [0.5, 0.75, 1.0],
    "M3": [2.0, 3.0, 4.0],
    "M4": [1.0, 1.5, 2.0],
}

# Test every possible combination: 3^4 = 81 cases
for m1, m2, m3, m4 in itertools.product(
    WIDTHS["M1"], WIDTHS["M2"],
    WIDTHS["M3"], WIDTHS["M4"]
):
    values = {"M1": m1, "M2": m2, "M3": m3, "M4": m4}

    # Replace transistor widths in the HSPICE netlist
    for device, width in values.items():
        netlist_text = re.sub(
            rf"(?m)^(\s*x{device}\b.*?\bw=)[0-9.]+u",
            rf"\g<1>{width}u",
            netlist_text
        )

    # Run HSPICE and collect the simulation results
    subprocess.run(["hspice", "-i", netlist_file, "-o", output_prefix])
