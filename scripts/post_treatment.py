import os
import datetime

def remove_duplicates_and_count(input_file, output_file):
    seen = set()
    total_rows = 0
    unique_rows = 0
    removed_due_to_x = 0

    with open(input_file, 'r') as infile, open(output_file, 'w') as outfile:
        for line in infile:
            stripped = line.strip()
            if not stripped:
                continue

            total_rows += 1

            # NEW: check number of X's
            parts = stripped.split(',')
            x_count = parts.count('X')
            # 5 is safe option 4 is more risky buy 3 times more valuable
            
            # Case 4: 89% noice so only 11% price of 100kr -> 11kr
            # 4 cover around 78.1% -> 21.9% fails
            # Expected cost 11kr ÷ 0.781 ≈ 14kr

            # Case 5: 67% noice 33% price of 100kr -> 33kr
            # 4 cover around 90.6% -> 9.4% fails
            # Expected cost 33kr ÷ 0.906 ≈ 36kr

            if x_count >= 4 and x_count !=0 :
                removed_due_to_x += 1
                continue

            # Existing duplicate check
            if stripped not in seen:
                seen.add(stripped)
                outfile.write(stripped + '\n')
                unique_rows += 1

    removed_duplicates = total_rows - unique_rows - removed_due_to_x

    print(f"Total rows read: {total_rows}")
    print(f"Unique rows kept: {unique_rows}")
    print(f"Removed (duplicates): {removed_duplicates}")
    print(f"Removed (>=4 X): {removed_due_to_x}")
    print(f"Output written to: {output_file}")



def analyze_positions(file_path):
    from collections import defaultdict

    all_possible = {'1', '2', 'X'}
    position_values = defaultdict(set)

    with open(file_path, 'r') as file:
        for line in file:
            parts = line.strip().split(',')
            for i, val in enumerate(parts):
                position_values[i].add(val)

    max_pos = max(position_values.keys())
    
    print(f"{'Position':<10}Missing")
    print("-" * 25)
    
    for i in range(max_pos + 1):
        seen = position_values.get(i, set())
        missing = sorted(all_possible - seen)
        missing_str = ','.join(missing) if missing else "-"
        print(f"{i+1:<10}{missing_str}")

# Define paths outside the function
current_year = datetime.datetime.now().year
week_number = datetime.datetime.now().isocalendar()[1]

output_dir = fr"C:\myRepo\svenskaspelForAlignerr\data\{current_year}\Week{week_number}"
os.makedirs(output_dir, exist_ok=True)

input_file = os.path.join(output_dir, "All_combinations.txt")
# Split the filename and extension
base, ext = os.path.splitext(input_file)
# Add the suffix before the extension
output_file = base + "_postTreated" + ext

# Run the function with defined file paths
remove_duplicates_and_count(input_file, output_file)
print(analyze_positions(input_file))
