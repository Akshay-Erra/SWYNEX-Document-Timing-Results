"""Run the testbench against the supplied CSV using Icarus Verilog."""
import argparse
import csv
import itertools
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ["case_id", "reset", "enable", "input_a", "input_b", "expected_output"]


def write_csv(name, fields, rows):
    with (ROOT / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--iverilog", default="iverilog")
    parser.add_argument("--vvp", default="vvp")
    parser.add_argument("--ivl-base", help="Optional Icarus lib/ivl directory")
    args = parser.parse_args()
    with (ROOT / "inputs/practice-data.csv").open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError("Unexpected CSV columns")
        rows = list(reader)
    vectors = [tuple(row[k] for k in FIELDS[1:]) for row in rows]
    if any(any(bit not in ("0", "1") for bit in v) for v in vectors):
        raise ValueError("Practice inputs must be explicit binary values")
    if len(rows) != 16 or {v[:4] for v in vectors} != set(itertools.product("01", repeat=4)):
        raise ValueError("Expected 16 unique input combinations")
    if len({row["case_id"] for row in rows if row["case_id"]}) != 16:
        raise ValueError("Case IDs must be unique and nonempty")

    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        (temp / "vectors.mem").write_text(
            "\n".join("".join(v) for v in vectors) + "\n", encoding="ascii")
        command = [args.iverilog, "-g2012", "-s", "tb_digital_controller",
                   "-o", str(temp / "simulation.vvp")]
        if args.ivl_base:
            command += ["-B", args.ivl_base]
        command += [str(ROOT / "digital_controller.v"), str(ROOT / "tb_digital_controller.v")]
        subprocess.run(command, cwd=temp, check=True)
        sim = subprocess.run([args.vvp, str(temp / "simulation.vvp")], cwd=temp,
                             check=True, capture_output=True, text=True)
        row_matches = re.findall(r"ROW (\d+) expected=([01]) observed=([01]) PASS", sim.stdout)
        test_matches = re.findall(r"TEST (T\d+) expected=([\w-]+) observed=([\w-]+) PASS", sim.stdout)
        if len(row_matches) != 16 or len(test_matches) != 3 or "SIMULATION PASS:" not in sim.stdout:
            raise RuntimeError("Incomplete simulation evidence")
        case_results = []
        for index, (n, expected, observed) in enumerate(row_matches):
            if int(n) != index or expected != vectors[index][4] or observed != expected:
                raise RuntimeError("Simulation result mismatch")
            case_results.append((rows[index]["case_id"], expected, observed, "PASS"))
        if any(expected != observed for _, expected, observed in test_matches):
            raise RuntimeError("Validation case mismatch")
        shutil.copyfile(temp / "waveform.vcd", ROOT / "waveform.vcd")

    write_csv("case-results.csv", ["case_id", "expected", "observed", "pass_fail"], case_results)
    labels = {"T01": "Normal input (HDL, source T08)",
              "T02": "Missing input (synthetic testbench check)",
              "T03": "Constraint violation (synthetic testbench check)"}
    write_csv("validation-results.csv",
              ["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"],
              [(tid, labels[tid], expected, observed, "PASS", "simulation.log")
               for tid, expected, observed in test_matches])
    clean = "\n".join(line for line in sim.stdout.splitlines()
                      if line.startswith(("ROW ", "TEST ", "SIMULATION PASS:")))
    (ROOT / "simulation.log").write_text(clean + "\n", encoding="utf-8")
    print("Simulation passed: 16 rows and 3 validation checks")


if __name__ == "__main__":
    main()
