import sys
import time
import psutil

# bounds of the length of input
MAX_LENGTH = 2000 
MAX_INDEX = 10
# hard code mismatch penalty and gap penalty 
delta = 30 
alpha = {
    ('A', 'A'): 0,   ('A', 'C'): 110, ('A', 'G'): 48,  ('A', 'T'): 94,
    ('C', 'A'): 110, ('C', 'C'): 0,   ('C', 'G'): 118, ('C', 'T'): 48,
    ('G', 'A'): 48,  ('G', 'C'): 118, ('G', 'G'): 0,   ('G', 'T'): 110,
    ('T', 'A'): 94,  ('T', 'C'): 48,  ('T', 'G'): 110, ('T', 'T'): 0
}

def process_memory():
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

def sequence_alignment(string1, string2, delta, alpha):
    sizeofstring1, sizeofstring2 = len(string1), len(string2)
    
    # create a dp table and initialized everything to 0
    dp = [[0] * (sizeofstring2 + 1) for i in range(sizeofstring1 + 1)]
    # created a backtrack matrix to keep track of decisions made while filling out the dp table
    backtrace = [[0] * (sizeofstring2 + 1) for i in range(sizeofstring1 + 1)]
    
    # initialized the base cases which is i* delta and j* delta
    for i in range(sizeofstring1 + 1):
        dp[i][0] = i * delta
        backtrace[i][0] = 1  
    for j in range(sizeofstring2 + 1):
        dp[0][j] = j * delta
        backtrace[0][j] = 2 
    
    # fills in the DP table
    for i in range(1, sizeofstring1 + 1):
        for j in range(1, sizeofstring2 + 1):
            mismatch_cost = alpha.get((string1[i-1], string2[j-1]), float('inf'))
            
            diagonal_cost = dp[i-1][j-1] + mismatch_cost #mismatch
            left_cost = dp[i][j-1] + delta #adds a gap to the first string
            up_cost = dp[i-1][j] + delta #adds a gap to the second string 
            
            # finds the  minimum cost and store the decision
            # prioritizes matches/mismatches over gaps when costs are equal
            if diagonal_cost <= left_cost and diagonal_cost <= up_cost:
                dp[i][j] = diagonal_cost
                backtrace[i][j] = 0  # move diagonal from (i,j) to (i-1,j-1)
            elif left_cost <= up_cost:
                dp[i][j] = left_cost
                backtrace[i][j] = 2  # move left in the dp table 
            else:
                dp[i][j] = up_cost
                backtrace[i][j] = 1  # move up in the dp table 
    
    # reconstruct the alignment
    align1, align2 = [], []
    i, j = sizeofstring1, sizeofstring2
    
    # backtrack from bottom-right to top-left
    while i > 0 or j > 0:
        if i > 0 and j > 0 and backtrace[i][j] == 0: # move diagonal from (i,j) to (i-1,j-1)
            align1.append(string1[i-1])
            align2.append(string2[j-1])
            i -= 1
            j -= 1
        elif backtrace[i][j] == 2:  # move left in the dp table 
            align1.append('_')
            align2.append(string2[j-1])
            j -= 1
        else:  # move up in the dp table 
            align1.append(string1[i-1])
            align2.append('_')
            i -= 1
    
    # add any remaining characters from the beginning
    while i > 0: # if there is a remaining character from string 1 just add a gap to the second string
        align1.append(string1[i-1])
        align2.append('_')
        i -= 1
    while j > 0: # add a gap to the 1st string a
        align1.append('_')
        align2.append(string2[j-1])
        j -= 1
    
    # reverse and combines  the alignments
    align1 = ''.join(reversed(align1))
    align2 = ''.join(reversed(align2))
    
    return dp[sizeofstring1][sizeofstring2], align1, align2

if __name__ == "__main__":
    
    # makes sure there is only two command line arguments 
    if len(sys.argv) != 3:
        print("Usage: python3 basic3.py <input_file> <output_file>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    # reads the input and compute alignment
    string1, string2 = read_input(input_file)
    # Measure time and memory
    start_mem = process_memory()
    (cost, align1, align2), time_taken = time_wrapper(sequence_alignment, string1, string2, delta, alpha)
    end_mem = process_memory()
    memory_consumed = end_mem - start_mem

    # writes the results to output file
    with open(output_file, 'w') as f:
        f.write(f"{cost}\n")
        f.write(f"{align1}\n")
        f.write(f"{align2}\n")
        f.write(f"Time taken: {time_taken} ms\n")
        f.write(f"Memory used: {memory_consumed} kb\n")

