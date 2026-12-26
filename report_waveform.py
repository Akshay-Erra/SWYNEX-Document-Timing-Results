"""Extract timing observations and a focused SVG from the simulation VCD."""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIGNALS = ["clk", "reset", "enable", "input_a", "input_b", "output_signal"]


def read_events():
    text = (ROOT / "waveform.vcd").read_text(encoding="ascii")
    header, body = text.split("$enddefinitions $end", 1)
    if not re.search(r"\$timescale\s+1ps\s+\$end", header):
        raise ValueError("Expected a 1 ps VCD timescale")
    codes = {}
    for code, name in re.findall(r"\$var (?:wire|reg) 1 (\S+) (\w+) \$end", header):
        if name in SIGNALS:
            codes[code] = name
    if set(codes.values()) != set(SIGNALS):
        raise ValueError("Required signals missing")
    events = []
    time = 0
    changes = {}
    for line in body.splitlines():
        line = line.strip()
        if line.startswith("#"):
            if changes:
                events.append((time, changes))
            time = int(line[1:])
            changes = {}
        elif len(line) == 2 and line[0] in "01xz" and line[1] in codes:
            changes[codes[line[1]]] = line[0]
    if changes:
        events.append((time, changes))
    return events


def main():
    events = read_events()
    with (ROOT / "inputs/practice-data.csv").open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    state, samples, transitions = {}, [], []
    for ps, changes in events:
        old = state.copy()
        state.update(changes)
        if old.get("output_signal") != state.get("output_signal"):
            transitions.append((ps, state.get("output_signal")))
        if old.get("clk") == "0" and state.get("clk") == "1":
            samples.append((ps, state.get("reset"), state.get("enable"),
                            state.get("input_a"), state.get("input_b"), state.get("output_signal")))
    if len(samples) != len(rows):
        raise ValueError("Clock edge count differs from practice rows")
    with (ROOT / "timing-observations.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["case_id", "rising_edge_ns", "reset", "enable", "input_a",
                         "input_b", "expected", "observed_after_edge"])
        for row, sample in zip(rows, samples):
            ps, r, e, a, b, out = sample
            if (r, e, a, b, out) != tuple(row[k] for k in
                    ["reset", "enable", "input_a", "input_b", "expected_output"]):
                raise ValueError("Waveform mismatch at " + row["case_id"])
            writer.writerow([row["case_id"], f"{ps / 1000:g}", r, e, a, b, row["expected_output"], out])

    # Focus on T07–T09, where the output rises and reset clears it.
    start, end = 60000, 90000
    left, right, top, step = 165, 855, 100, 47
    def x(ps):
        return left + (ps - start) * (right - left) / (end - start)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="430" viewBox="0 0 900 430">',
             '<rect width="900" height="430" fill="#ffffff"/>',
             '<g font-family="Arial, sans-serif" fill="#17253b">',
             '<text x="20" y="30" font-size="20" font-weight="bold">Controller waveform · 60–90 ns</text>',
             '<text x="20" y="52" font-size="13">VCD excerpt · dashed lines mark rising clock edges</text>']
    for ns in range(60, 91, 5):
        xx = x(ns * 1000)
        dash = ' stroke-dasharray="5 4"' if ns in (65, 75, 85) else ""
        parts.append(f'<line x1="{xx}" y1="76" x2="{xx}" y2="374" stroke="#b7c4d3"{dash}/>')
        parts.append(f'<text x="{xx}" y="399" text-anchor="middle" font-size="12">{ns}</text>')
    for j, signal in enumerate(SIGNALS):
        y = top + j * step
        parts.append(f'<text x="20" y="{y+14}" font-size="14">{signal}</text>')
        value = "x"
        for ps, changes in events:
            if ps <= start:
                value = changes.get(signal, value)
        def level(v):
            return y if v == "1" else y + 23 if v == "0" else y + 12
        path = [f"M {left} {level(value)}"]
        for ps, changes in events:
            if start < ps <= end and signal in changes and changes[signal] != value:
                xx = x(ps)
                path.append(f"H {xx} V {level(changes[signal])}")
                value = changes[signal]
        path.append(f"H {right}")
        color = "#147d64" if signal == "output_signal" else "#285c9e"
        parts.append(f'<path d="{" ".join(path)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
    parts += ['<text x="875" y="399" font-size="12">ns</text>', '</g></svg>']
    (ROOT / "waveform-excerpt.svg").write_text("\n".join(parts), encoding="utf-8")
    print("Timing observations and waveform excerpt generated")


if __name__ == "__main__":
    main()
