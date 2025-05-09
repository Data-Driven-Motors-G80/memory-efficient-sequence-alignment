import sys
import time
import platform
import psutil
if platform.system() == 'Windows':
    import tracemalloc
else:
    import resource
    
# bounds of the length of input
MAX_LENGTH = 20000 
MAX_INDEX = 20
# hard code mismatch penalty and gap penalty 
delta = 30 
alpha = {
    ('A', 'A'): 0,   ('A', 'C'): 110, ('A', 'G'): 48,  ('A', 'T'): 94,
    ('C', 'A'): 110, ('C', 'C'): 0,   ('C', 'G'): 118, ('C', 'T'): 48,
    ('G', 'A'): 48,  ('G', 'C'): 118, ('G', 'G'): 0,   ('G', 'T'): 110,
    ('T', 'A'): 94,  ('T', 'C'): 48,  ('T', 'G'): 110, ('T', 'T'): 0
}

# function to calculate the memory usage of the program
# it uses the tracemalloc module for windows and resource module for linux
def process_memory():
    if platform.system() != 'Windows':
        # linux
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    else:
        # windows
        process = psutil.Process()
        memory_info = process.memory_info()
        memory_consumed = int(memory_info.rss / 1024)  # in KB
        return memory_consumed
def time_wrapper(func, *args):
    start_time = time.time()
    result = func(*args)
    end_time = time.time()
    time_taken = (end_time - start_time) * 1000  # in milliseconds
    return result, int(time_taken)
def generate_strings(base_string, indices):
    for index in indices:
        # insert after index + 1
        insert_pos = index + 1 
        # base = base[:index + 1] + base + base[index + 1:]
        base_string = base_string[:insert_pos] + base_string + base_string[insert_pos:]
    return base_string

def read_input(filename):
    with open(filename, 'r') as file:
        lines = [line.strip() for line in file if line.strip()]
    
    # this is the first base string 
    base_string1 = lines[0]
    indices1 = []
    i = 1
    while i < len(lines) and lines[i].isdigit():
        indices1.append(int(lines[i]))
        i += 1

    # this is the second base strings
    base_string2 = lines[i]
    indices2 = [int(x) for x in lines[i+1:]]
    # validate input
    if len(base_string1) > MAX_LENGTH or len(base_string2) > MAX_LENGTH:
        print("Error: Base string length exceeds allowed maximum.")
        sys.exit(1)
    if len(indices1) > MAX_INDEX or len(indices2) > MAX_INDEX:
        print("Error: Number of indices exceeds allowed maximum.")
        sys.exit(1)
    generated_string1 = generate_strings(base_string1, indices1)
    generated_string2 = generate_strings(base_string2, indices2)
    # validate generated string length
    if len(generated_string1) > MAX_LENGTH or len(generated_string2) > MAX_LENGTH:
        print("Error: Generated string length exceeds allowed maximum.")
        sys.exit(1)
    return generated_string1, generated_string2


### the above code is the same as the basic_3.py version ###
def forward_dp(string1, string2, delta, alpha):
    n = len(string1)
    m = len(string2)
    # create a DP table and initialized everything 
    prev = [j * delta for j in range(m + 1)]
    curr = [0] * (m + 1)

    # fills in DP
    for i in range(1, n + 1):
        curr[0] = i * delta
        for j in range(1, m + 1):
            diagonal_cost = prev[j - 1] + alpha[(string1[i - 1], string2[j - 1])]
            up_cost = prev[j] + delta
            left_cost = curr[j - 1] + delta
            curr[j] = min(diagonal_cost, up_cost, left_cost)
        prev, curr = curr, prev
    return prev

def backward_dp(string1, string2, delta, alpha):
    n = len(string1)
    m = len(string2)
    # create a DP table and initialized everything 
    prev = [j * delta for j in range(m + 1)]
    curr = [0] * (m + 1)

    # fills in DP
    for i in range(1, n + 1):
        curr[0] = i * delta
        for j in range(1, m + 1):
            diagonal_cost = prev[j - 1] + alpha[(string1[i - 1], string2[j - 1])]
            up_cost = prev[j] + delta
            left_cost = curr[j - 1] + delta
            curr[j] = min(diagonal_cost, up_cost, left_cost)
        prev, curr = curr, prev
    return prev

# it is the same as the basic alignment function but uses only two rows of the dp table
def basic_alignment(x, y, delta, alpha):
    """Handles base cases with full DP and backtracking"""
    m, n = len(x), len(y)
    
    # initialize DP table and backtrace matrix
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    backtrace = [[0] * (n + 1) for _ in range(m + 1)]  # 0=diagonal, 1=up, 2=left
    
    # base cases
    for i in range(m + 1):
        dp[i][0] = i * delta
        backtrace[i][0] = 1  # up
    for j in range(n + 1):
        dp[0][j] = j * delta
        backtrace[0][j] = 2  # left
    
    # fill DP table
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            mismatch = alpha[(x[i-1], y[j-1])]
            diagonal_cost = dp[i-1][j-1] + mismatch
            up_cost = dp[i-1][j] + delta
            left_cost = dp[i][j-1] + delta
            
            dp[i][j] = min(diagonal_cost, up_cost, left_cost)
            
            # track direction
            if dp[i][j] == diagonal_cost:
                backtrace[i][j] = 0
            elif dp[i][j] == up_cost:
                backtrace[i][j] = 1
            else:
                backtrace[i][j] = 2
    
    # reconstruct alignment
    align1, align2 = [], []
    i, j = m, n
    while i > 0 or j > 0:
        if backtrace[i][j] == 0:  # diagonal
            align1.append(x[i-1])
            align2.append(y[j-1])
            i -= 1
            j -= 1
        elif backtrace[i][j] == 1:  # up
            align1.append(x[i-1])
            align2.append('_')
            i -= 1
        else:  # left
            align1.append('_')
            align2.append(y[j-1])
            j -= 1
    
    # handle remaining gaps
    while i > 0:
        align1.append(x[i-1])
        align2.append('_')
        i -= 1
    while j > 0:
        align1.append('_')
        align2.append(y[j-1])
        j -= 1
    
    return (
        ''.join(reversed(align1)),
        ''.join(reversed(align2)),
        dp[m][n]
    )

# divide and conquer approach to find the optimal alignment of two strings
# after splitting string1 into two halves and finding the optimal alignment of the two halves with string2
# this approach is able to solve the subproblems independently because the constraint
# of not having crossing indices is satisfied
def memory_efficient_alignment(string1, string2, delta, alpha):
    n = len(string1)
    m = len(string2)
    
    # base case 1: string1 is empty
    if n == 0:
        return ('_' * m, string2, m * delta)  # return string of gaps
    
    # base case 2: string2 is empty
    if m == 0:
        return (string1, '_' * n, n * delta)  # return string of gaps
    
    # base case 23: handle small cases with basic alignment
    if n <= 1 or m <= 1:
        return basic_alignment(string1, string2, delta, alpha)
    
    mid = n // 2

    # forward pass
    f_score = forward_dp(string1[:mid], string2, delta, alpha)
    # backward pass
    b_score = backward_dp(string1[mid:][::-1], string2[::-1], delta, alpha)[::-1]
    
    split = min(range(len(f_score)), key=lambda j: f_score[j] + b_score[j])
    
    # recursive calls
    a1, a2, c1 = memory_efficient_alignment(string1[:mid], string2[:split], delta, alpha)
    b1, b2, c2 = memory_efficient_alignment(string1[mid:], string2[split:], delta, alpha)
    
    return (a1 + b1, a2 + b2, c1 + c2)

if __name__ == "__main__":
    # check if the platform is Windows and start memory tracing
    if platform.system() == 'Windows':
        tracemalloc.start()
    # makes sure there is only two command line arguments 
    if len(sys.argv) != 3:
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    # start measurements
    start_time = time.time()
    start_mem = process_memory()

    # reads the input and compute alignment
    string1, string2 = read_input(input_file)
#     align1, align2, cost = memory_efficient_alignment(string1, string2, delta, alpha)
    start_mem = process_memory()
    (align1, align2, cost), total_time = time_wrapper(memory_efficient_alignment, string1, string2, delta, alpha)
    end_mem = process_memory()
    # calculate metrics
#     end_time = time.time()
    end_mem = process_memory()
#     total_time = (end_time - start_time) * 1000  # milliseconds
    total_mem = end_mem - start_mem  # kb

    # writes the results to output file
    with open(sys.argv[2], 'w') as f:
        f.write(f"{cost}\n")
        f.write(f"{align1}\n")
        f.write(f"{align2}\n")
        f.write(f"Time taken: {total_time:.2f} ms\n")
        f.write(f"Memory used: {total_mem:.1f} kb\n")
