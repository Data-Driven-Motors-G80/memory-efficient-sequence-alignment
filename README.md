# Memory-Efficient Sequence Alignment

Two Python implementations of global DNA sequence alignment, plus a benchmark of how their time and memory grow with input size. Built as a three-person team project for USC CSCI 570 (Analysis of Algorithms), Spring 2025.

| | `basic_3.py` | `efficient_3.py` |
|---|---|---|
| Approach | Bottom-up dynamic programming with a backtrace matrix | Divide and conquer: a forward and a backward DP pass find the split point, then each half is solved recursively; small subproblems fall back to the basic DP |
| Memory | O(m·n) | O(m+n) |
| Time | O(m·n) | O(m·n), with a larger constant |

The alignment cost uses a gap penalty of 30 and a fixed mismatch matrix over A, C, G, T (see `alpha` in the code).

## Input and output

Each input file holds a base string followed by the positions where the string is repeatedly inserted into itself to build the full string, and then the same for a second string. See `SampleTestCases/` and `datapoints/` for examples.

The program writes five lines: the alignment cost, the two aligned strings (`_` marks a gap), the running time in milliseconds, and the memory used in KB.

## Run it

```bash
pip install psutil
python3 basic_3.py SampleTestCases/input1.txt out_basic.txt
python3 efficient_3.py SampleTestCases/input1.txt out_efficient.txt
```

`basic_3.sh` and `efficient_3.sh` wrap the same commands: `./basic_3.sh <input> <output>`.

To regenerate the plots from the `Plot/out_*.txt` results, run `python3 Plot/plot_results.py` (needs `matplotlib`).

## Results

Problem size is m+n, the combined length of the two generated strings. Full table: [`Plot/plot_data_table.md`](Plot/plot_data_table.md).

| m+n | Basic time (ms) | Efficient time (ms) | Basic memory (KB) | Efficient memory (KB) |
|---:|---:|---:|---:|---:|
| 256 | 8 | 118 | 788 | 188 |
| 1024 | 141 | 2,743 | 1,776 | 388 |
| 2048 | 780 | 14,634 | 2,064 | 832 |
| 3072 | 1,763 | 89,353 | 2,604 | 968 |
| 3968 | 2,475 | 51,385 | 1,444 | 1,420 |

![Memory usage vs problem size](Plot/memory_usage_vs_problem_size_with_table.png)
![CPU time vs problem size](Plot/cpu_time_vs_problem_size_with_table.png)

What the data shows:

- The efficient version uses clearly less memory in the middle of the measured range (for example 832 KB vs 2,064 KB at m+n = 2048), at the cost of much longer running times.
- The memory numbers are measured with process-level counters, so they are noisy. The basic version's memory drops at the largest sizes instead of growing, and the two converge at m+n = 3968. Treat them as rough trends rather than exact figures.
- The efficient version's slowdown (about 5x to 20x here) is larger than the roughly constant-factor overhead this approach usually has. This was not profiled further, and pure-Python recursion and the measurement setup are likely contributors.

## Team and contributions

Built by Khalid Ali, Chang Liu and [x1sauce](https://github.com/x1sauce). Based on the commit history:

- **Khalid Ali:** input parsing, the basic DP with alignment reconstruction, the shell wrappers, the benchmark plotting script, and output-format fixes.
- **x1sauce:** the first version of the efficient (divide-and-conquer) implementation.
- **Chang Liu:** unified the time and memory measurement, added input bound checks, reworked the efficient implementation, and fixed bugs.
