# Ai log - Caden - FiFo

> The prompt

Generate a coverage model for this Fifo Spec. Make sure it covers all boundaries. Include coverpoints, bins, crosses, and make sure that no edge case goes uncovered.

> The prediction

I predict that the AI will miss a cross that needs to be covered. I imagine it will forget an edge case or that it might not even create crosses.

> The output
The AI assistant I used created a SystemVerilog Implementation of the coverage model. 

> The problems
The largest problem is that it created the coverage model in system verilog. This is significantly worse than it being in python using cocotb.

One notable cross that the AI assistant creates is Occupancy x effective actions. In the SystemVerilog Model, it creates this using do_wr, and do_rd. This is actually a problem because it uses the read and write enable signals only if they are successful. Thus, it uses the action that was produced, not requested. This can make it difficult to actually track overflow and underflow.

> The fixes
I asked the AI to convert it into python using cocotb and pyuvm.

I implemented two coverpoints for dropped writes and ignored reads.