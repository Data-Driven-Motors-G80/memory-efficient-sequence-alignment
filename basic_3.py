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

    print("Final expanded string 1:", generated_string1)
    print("Final expanded string 2:", generated_string2)

    return generated_string1, generated_string2

def sequence_alignment(string1, string2, delta, alpha):
  sizeofstring1, sizeofstring2 = len(string1), len(string2)
  
  #create a dp table and initialized everything to -0
  dp = [[0] * (sizeofstring2 + 1) for _ in range(sizeofstring1 + 1)]
  
  # initialized the base cases which is i* delta and j* delta
  for i in range(sizeofstring1 + 1):
      dp[i][0] = i * delta
  for j in range(sizeofstring2 + 1):
      dp[0][j] = j * delta
  

  for i in range(1, sizeofstring1 + 1):
      for j in range(1, sizeofstring2 + 1):
          try:
              mismatch_cost = alpha[(string1[i - 1], string2[j - 1])]
          except KeyError:
              mismatch_cost = float('inf')
          dp[i][j] = min(
              dp[i - 1][j - 1] + mismatch_cost,  #theres a mismatch 
              dp[i - 1][j] + delta, #adds a gap to first string
              dp[i][j - 1] + delta  #adds a gap in the second string 
          )
  
  return dp[sizeofstring1][sizeofstring2]

if __name__ == "__main__":
  generated_string1, generated_string2 = read_input('input.txt')
  alignment_cost = sequence_alignment(generated_string1, generated_string2, delta, alpha)
  print(f"Minimum alignment cost: {alignment_cost}")