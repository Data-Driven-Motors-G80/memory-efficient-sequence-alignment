#bounds of the length of s1 and s2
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
  #checks the bounds 
  if len(base_string) * 2 > MAX_LENGTH:
    raise ValueError("Exceeded max allowed length of 2000.")
  return base_string

def read_input(filename):
  with open(filename, 'r') as file:
      lines = [line.strip() for line in file if line.strip()]
  
  # this is the first base string 
  base_string1 = lines[0]
  indices1 = []
  i = 1
  #isdigit() checks the lines that are integers 
  while i < len(lines) and lines[i].isdigit():
      indices1.append(int(lines[i]))
      i += 1

  #this is the second base strings
  base_string2 = lines[i]
  indices2 = [int(x) for x in lines[i+1:]]

  # Process both sequences with insert-after behavior
  generated_string1 = generate_strings(base_string1, indices1)
  generated_string2 = generate_strings(base_string2, indices2)

  print("Generated string 1 from base string 1:", generated_string1)
  print("Generated string 2 from base string 2:", generated_string2)

  return generated_string1, generated_string2

if __name__ == "__main__":
  read_input('input.txt')
