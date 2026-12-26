# Document Timing and Results

Task 4 · VLSI Design Internship · Simulated digital controller

Read [simulation-report.md](simulation-report.md) for timing assumptions,
waveform observations, results and limitations. The [waveform excerpt](waveform-excerpt.svg)
shows the output rising and clearing. The full trace is `waveform.vcd`.

## Files and workflow

1. Original synthetic CSV files are preserved in `inputs/`. Case IDs are
   text. Reset, enable, input_a, input_b and expected_output are unitless bits.
2. The Task 3 controller and self-checking testbench are in the two `.v` files.
3. `validate.py` checks the CSV and converts it to temporary simulation vectors.
4. Icarus Verilog runs the testbench. The script saves the log, VCD,
   `case-results.csv` and `validation-results.csv`.
5. `report_waveform.py` checks the recorded rising-edge values against the
   source and generates `timing-observations.csv` and the SVG excerpt.

## Reproduce

Install Python 3 and Icarus Verilog with `iverilog` and `vvp` on PATH.
From this directory run

```text
python validate.py
python report_waveform.py
```

For a relocated installation, pass `--iverilog PATH --vvp PATH` and optionally
`--ivl-base PATH` to `validate.py`. The recorded run used Icarus Verilog 12.0
on Windows. The report's numerical examples refer to the supplied data.
The simulation uses a 10 ns clock. No physical timing signoff was performed.
