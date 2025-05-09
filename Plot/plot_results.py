import os
import subprocess
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
# Set clean style
plt.style.use('seaborn-v0_8-whitegrid')

# Always resolve all paths relative to the project root
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATAPOINTS_DIR = os.path.join(PROJECT_ROOT, 'datapoints')
BASIC_SCRIPT = os.path.join(PROJECT_ROOT, 'basic_3.py')
EFFICIENT_SCRIPT = os.path.join(PROJECT_ROOT, 'efficient_3.py')
PLOT_DIR = os.path.dirname(os.path.abspath(__file__))

basic_results = []
efficient_results = []
problem_sizes = []
input_files = sorted(f for f in os.listdir(DATAPOINTS_DIR) if f.endswith('.txt'))

# Helper to generate strings from input file (copied from project code)
def generate_strings(base_string, indices):
    for index in indices:
        insert_pos = index + 1
        base_string = base_string[:insert_pos] + base_string + base_string[insert_pos:]
    return base_string

def get_problem_size(input_path):
    with open(input_path, 'r') as file:
        lines = [line.strip() for line in file if line.strip()]
    base_string1 = lines[0]
    indices1 = []
    i = 1
    while i < len(lines) and lines[i].isdigit():
        indices1.append(int(lines[i]))
        i += 1
    base_string2 = lines[i]
    indices2 = [int(x) for x in lines[i+1:]]
    gen1 = generate_strings(base_string1, indices1)
    gen2 = generate_strings(base_string2, indices2)
    return len(gen1) + len(gen2)

def parse_basic_output(output_path):
    with open(output_path, 'r') as f:
        lines = [line.strip() for line in f if line.strip()]
    time_line = [l for l in lines if l.startswith('Time taken:')][0]
    mem_line = [l for l in lines if l.startswith('Memory used:')][0]
    time_ms = float(time_line.split(':')[1].split()[0])
    mem_kb = float(mem_line.split(':')[1].split()[0])
    return time_ms, mem_kb

def parse_efficient_output(output_path):
    with open(output_path, 'r') as f:
        lines = [line.strip() for line in f if line.strip()]
    time_line = [l for l in lines if l.startswith('Time taken:')][0]
    mem_line = [l for l in lines if l.startswith('Memory used:')][0]
    time_ms = float(time_line.split(':')[1].split()[0])
    mem_kb = float(mem_line.split(':')[1].split()[0])
    return time_ms, mem_kb

# Ensure plot directory exists
os.makedirs(PLOT_DIR, exist_ok=True)

for input_file in input_files:
    input_path = os.path.join(DATAPOINTS_DIR, input_file)
    out_basic = os.path.join(PLOT_DIR, f'out_basic_{input_file}')
    out_efficient = os.path.join(PLOT_DIR, f'out_efficient_{input_file}')
    # Run basic
    subprocess.run(['python', BASIC_SCRIPT, input_path, out_basic], check=True)
    # Run efficient
    subprocess.run(['python', EFFICIENT_SCRIPT, input_path, out_efficient], check=True)
    # Parse results
    basic_time, basic_mem = parse_basic_output(out_basic)
    eff_time, eff_mem = parse_efficient_output(out_efficient)
    size = get_problem_size(input_path)
    problem_sizes.append(size)
    basic_results.append((basic_time, basic_mem))
    efficient_results.append((eff_time, eff_mem))

# Sort by problem size
zipped = sorted(zip(problem_sizes, basic_results, efficient_results))
problem_sizes, basic_results, efficient_results = zip(*zipped)

# Assign variable names
basic_vars = [f"B{i+1}" for i in range(len(problem_sizes))]
efficient_vars = [f"E{i+1}" for i in range(len(problem_sizes))]

# Prepare data for the table
cpu_table_data = []
mem_table_data = []
for i, (size, (b_time, b_mem), (e_time, e_mem)) in enumerate(zip(problem_sizes, basic_results, efficient_results)):
    cpu_table_data.append([basic_vars[i], 'Basic', size, f"{b_time:.2f}"])
    cpu_table_data.append([efficient_vars[i], 'Efficient', size, f"{e_time:.2f}"])
    mem_table_data.append([basic_vars[i], 'Basic', size, f"{b_mem:.1f}"])
    mem_table_data.append([efficient_vars[i], 'Efficient', size, f"{e_mem:.1f}"])

# Write data table as Markdown
with open(os.path.join(PLOT_DIR, 'plot_data_table.md'), 'w') as f:
    f.write("# Data Table for Memory Usage and CPU Time\n\n")
    f.write("| Variable | Algorithm  | Problem Size (m+n) | CPU Time (ms) | Memory Usage (KB) |\n")
    f.write("|----------|------------|--------------------|---------------|-------------------|\n")
    for i, (size, (b_time, b_mem), (e_time, e_mem)) in enumerate(zip(problem_sizes, basic_results, efficient_results)):
        f.write(f"| {basic_vars[i]} | Basic     | {size} | {b_time:.2f} | {b_mem:.1f} |\n")
        f.write(f"| {efficient_vars[i]} | Efficient | {size} | {e_time:.2f} | {e_mem:.1f} |\n")

# --- CPU TIME PLOT ---
fig, ax = plt.subplots(figsize=(18, 14), dpi=150)
ax.plot(problem_sizes, [b[0] for b in basic_results], '-o', label='Basic', color='#1f77b4', markersize=10, markeredgecolor='black', alpha=0.85)
ax.plot(problem_sizes, [e[0] for e in efficient_results], '-s', label='Efficient', color='#ff7f0e', markersize=10, markeredgecolor='black', alpha=0.85)
for x, y, var in zip(problem_sizes, [b[0] for b in basic_results], basic_vars):
    ax.annotate(var, (x, y), textcoords="offset points", xytext=(0,12), ha='center', fontsize=14, color='#1f77b4', fontweight='bold')
for x, y, var in zip(problem_sizes, [e[0] for e in efficient_results], efficient_vars):
    ax.annotate(var, (x, y), textcoords="offset points", xytext=(0,-18), ha='center', fontsize=14, color='#ff7f0e', fontweight='bold')
ax.set_xlabel('Problem size (m+n)', fontsize=18)
ax.set_ylabel('CPU time (ms)', fontsize=18)
ax.set_title('CPU Time vs Problem Size', fontsize=22)
ax.legend(title='Algorithm', fontsize=16, title_fontsize=18, loc='upper left', frameon=True)
ax.grid(True, which='both', linestyle='--', linewidth=0.5)

# Add much bigger table below
cpu_table_df = pd.DataFrame(cpu_table_data, columns=['Var', 'Alg', 'Size', 'CPU(ms)'])
table = plt.table(cellText=cpu_table_df.values, colLabels=cpu_table_df.columns, cellLoc='center', loc='bottom', bbox=[0.0, -1.5, 1, 1.2])
table.auto_set_font_size(False)
table.set_fontsize(18)
plt.subplots_adjust(left=0.08, bottom=0.60)  # More space below
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, 'cpu_time_vs_problem_size_with_table.png'), dpi=200)
plt.close()

# --- MEMORY USAGE PLOT ---
fig, ax = plt.subplots(figsize=(18, 14), dpi=150)
ax.plot(problem_sizes, [b[1] for b in basic_results], '-o', label='Basic', color='#1f77b4', markersize=10, markeredgecolor='black', alpha=0.85)
ax.plot(problem_sizes, [e[1] for e in efficient_results], '-s', label='Efficient', color='#ff7f0e', markersize=10, markeredgecolor='black', alpha=0.85)
for x, y, var in zip(problem_sizes, [b[1] for b in basic_results], basic_vars):
    ax.annotate(var, (x, y), textcoords="offset points", xytext=(0,12), ha='center', fontsize=14, color='#1f77b4', fontweight='bold')
for x, y, var in zip(problem_sizes, [e[1] for e in efficient_results], efficient_vars):
    ax.annotate(var, (x, y), textcoords="offset points", xytext=(0,-18), ha='center', fontsize=14, color='#ff7f0e', fontweight='bold')
ax.set_xlabel('Problem size (m+n)', fontsize=18)
ax.set_ylabel('Memory usage (KB)', fontsize=18)
ax.set_title('Memory Usage vs Problem Size', fontsize=22)
ax.legend(title='Algorithm', fontsize=16, title_fontsize=18, loc='upper left', frameon=True)
ax.grid(True, which='both', linestyle='--', linewidth=0.5)

# Add much bigger table below
mem_table_df = pd.DataFrame(mem_table_data, columns=['Var', 'Alg', 'Size', 'Mem(KB)'])
table = plt.table(cellText=mem_table_df.values, colLabels=mem_table_df.columns, cellLoc='center', loc='bottom', bbox=[0.0, -1.5, 1, 1.2])
table.auto_set_font_size(False)
table.set_fontsize(18)
plt.subplots_adjust(left=0.08, bottom=0.60)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, 'memory_usage_vs_problem_size_with_table.png'), dpi=200)
plt.close()

print('Plots and data table saved in the plot folder as *_with_table.png and plot_data_table.md')
