import sys

#bounds of the length of
MAX_LENGTH = 2000 
#hard code mismatch penalty and gap penalty 
delta = 30 
alpha = {
    ('A', 'A'): 0,   ('A', 'C'): 110, ('A', 'G'): 48,  ('A', 'T'): 94,
    ('C', 'A'): 110, ('C', 'C'): 0,   ('C', 'G'): 118, ('C', 'T'): 48,
    ('G', 'A'): 48,  ('G', 'C'): 118, ('G', 'G'): 0,   ('G', 'T'): 110,
    ('T', 'A'): 94,  ('T', 'C'): 48,  ('T', 'G'): 110, ('T', 'T'): 0
}

def generate_strings(base_string, indices):
    for index in indices:
        #insert after index + 1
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

    #this is the second base strings
    base_string2 = lines[i]
    indices2 = [int(x) for x in lines[i+1:]]

    generated_string1 = generate_strings(base_string1, indices1)
    generated_string2 = generate_strings(base_string2, indices2)

    return generated_string1, generated_string2


### the above code is the same as the basic_3.py version ###
def forward_dp(string1, string2, delta, alpha):
    n = len(string1)
    m = len(string2)
    # create a dp table and initialized everything 
    prev = [j * delta for j in range(m + 1)]
    curr = [0] * (m + 1)

    # fills in 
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
    # create a dp table and initialized everything 
    prev = [j * delta for j in range(m + 1)]
    curr = [0] * (m + 1)

    # fills in 
    for i in range(1, n + 1):
        curr[0] = i * delta
        for j in range(1, m + 1):
            diagonal_cost = prev[j - 1] + alpha[(string1[n - i], string2[m - j])]
            up_cost = prev[j] + delta
            left_cost = curr[j - 1] + delta
            curr[j] = min(diagonal_cost, up_cost, left_cost)
        prev, curr = curr, prev
    return prev

# divide and conquer approach to find the optimal alignment of two strings
# after splitting string1 into two halves and finding the optimal alignment of the two halves with string2
# this approach is able to solve the subproblems independently because the constraint
# of not having crossing indices is satisfied
def memory_efficient_alignment(string1, string2, delta, alpha):
    n = len(string1)
    m = len(string2)
    if n == 0:
        return ['_']*n, string2, n * delta
    if m == 0:
        return string1, ['_']*m, m * delta
    if n == 1 or m == 1:
        # return sequence_alignment(string1, string2, delta, alpha)
        return "the basic alignment function"

    mid = n // 2

    # forward pass
    f_score = forward_dp(string1[:mid], string2, delta, alpha)
    # backward pass
    b_score = backward_dp(string1[mid:][::-1], string2[::-1], delta, alpha)[::-1]

    # find the optimal split point
    min_cost = float('inf')
    split_point = 0
    for j in range(m + 1):
        cost = f_score[j] + b_score[j]
        if cost < min_cost:
            min_cost = cost
            split_point = j
    # recursive calls
    align1_left, align2_left, cost_left = memory_efficient_alignment(string1[:mid], string2[:split_point], delta, alpha)
    align1_right, align2_right, cost_right = memory_efficient_alignment(string1[mid:], string2[split_point:], delta, alpha)

    return (align1_left + align1_right, align2_left + align2_right, cost_left + cost_right)

if __name__ == "__main__":
    #makes sure there is only two command line arguments 
    if len(sys.argv) != 3:
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    # reads the input and compute alignment
    string1, string2 = read_input(input_file)
    cost, align1, align2 = memory_efficient_alignment(string1, string2, delta, alpha)

    # writes the results to output file
    with open(sys.argv[2], 'w') as f:
        f.write(f"{cost}\n")
        f.write(f"{align1}\n")
        f.write(f"{align2}\n")
