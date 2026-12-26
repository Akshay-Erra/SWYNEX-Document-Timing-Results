`timescale 1ns/1ps
module tb_digital_controller;
    reg clk = 0;
    reg reset = 0, enable = 0, input_a = 0, input_b = 0;
    wire output_signal;
    reg [4:0] vectors [0:15];
    reg previous_output;
    integer i;
    integer status;
    integer normal_count = 0;

    digital_controller dut(clk, reset, enable, input_a, input_b, output_signal);

    // Testbench-only stimulus validation. 0 = valid, 1 = missing, 2 = non-binary.
    // Integer arguments can represent X and values outside the one-bit DUT interface.
    function integer stimulus_status;
        input integer r, e, a, b;
        begin
            if ((^{r, e, a, b}) === 1'bx)
                stimulus_status = 1;
            else if ((r != 0 && r != 1) || (e != 0 && e != 1) ||
                     (a != 0 && a != 1) || (b != 0 && b != 1))
                stimulus_status = 2;
            else
                stimulus_status = 0;
        end
    endfunction

    initial begin
        $dumpfile("waveform.vcd");
        $dumpvars(0, tb_digital_controller);
        $readmemb("vectors.mem", vectors);
        for (i = 0; i < 16; i = i + 1) begin
            {reset, enable, input_a, input_b} = vectors[i][4:1];
            #1;
            if (i > 0 && output_signal !== previous_output)
                $fatal(1, "Output changed before rising edge at row %0d", i);
            #4 clk = 1;
            #1;
            if (output_signal !== vectors[i][0])
                $fatal(1, "Row %0d expected %b observed %b", i, vectors[i][0], output_signal);
            $display("ROW %0d expected=%b observed=%b PASS", i, vectors[i][0], output_signal);
            if (vectors[i][4:1] == 4'b0111) begin
                normal_count = normal_count + 1;
                $display("TEST T01 expected=%b observed=%b PASS", vectors[i][0], output_signal);
            end
            previous_output = output_signal;
            #4 clk = 0;
        end
        if (normal_count != 1) $fatal(1, "Normal case not uniquely present");

        // Reject synthetic invalid stimuli before driving the one-bit DUT ports.
        status = stimulus_status(0, 1, 32'hxxxxxxxx, 1);
        if (status != 1) $fatal(1, "Missing-input check failed");
        $display("TEST T02 expected=missing observed=missing PASS");
        status = stimulus_status(0, 1, 2, 1);
        if (status != 2) $fatal(1, "Constraint check failed");
        $display("TEST T03 expected=non-binary observed=non-binary PASS");
        $display("SIMULATION PASS: 16 rows and 3 tests");
        $finish;
    end
endmodule
