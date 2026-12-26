# Digital controller simulation report

## Scope

Task 4 documents the Task 3 testbench run for the fictional digital controller.
The report describes RTL simulation timing. Physical signoff was not performed.

## Setup and assumptions

The controller samples reset, enable, input_a and input_b on the rising clock
edge. Reset is active high and synchronous. Reset clears the registered
output. With reset low, enable high loads the AND of the two data inputs.
Enable low loads zero. The output holds between rising edges.

The practice CSV has no timing information. The testbench assumes a 10 ns
clock period with a 50% duty cycle. Inputs are set at the start of each
10 ns interval. The first rising edge occurs at 5 ns. Output comparisons
occur 1 ns after each rising edge to allow the RTL update to settle.
The output is unknown before the first reset or sampling edge.

## Waveform observations

The [waveform excerpt](waveform-excerpt.svg) comes from the recorded VCD.
The full trace is in `waveform.vcd`. The signal values at each rising edge
are listed in `timing-observations.csv`.

| Source case | Rising edge | Observation |
| --- | --- | --- |
| T07 | 65 ns | input_a = 1 and input_b = 0, so output remains 0. |
| T08 | 75 ns | Enable and both inputs are 1 with reset low, so output becomes 1. |
| T09 | 85 ns | Reset is high at the edge, so output clears to 0. |

The VCD records the output changes at the clock-edge simulation times.
RTL delta cycles do not represent measured physical propagation delay.

## Results

All 16 supplied input combinations matched the expected output.
The three requested validation checks are recorded in
`validation-results.csv` and `simulation.log`.

| Check | Expected | Observed |
| --- | --- | --- |
| Normal input, source T08 | 1 | 1 |
| Synthetic missing input | Rejected as missing | Rejected as missing |
| Synthetic non-binary input | Rejected as non-binary | Rejected as non-binary |

The last two checks exercise the testbench stimulus validator. The DUT has
one-bit ports, so an integer value of 2 is rejected before it reaches them.

## Limitations

No synthesis, placement, routing, static timing analysis or hardware tests
were performed. Setup time, hold time, clock uncertainty and maximum
frequency are unmeasured. The 10 ns period is a simulation choice.
No physical signoff or timing closure is claimed.
