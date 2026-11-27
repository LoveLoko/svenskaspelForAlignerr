import itertools
import tkinter as tk
from tkinter import messagebox
import numpy as np
import json
import os
import datetime
import logging
from utilita.Generate_json import generate_draw_json
from utilita.Get_fetching_number import calculate_week_number
from utilita.Manual_recombination import process_and_save_combos

def ask_first_generation():
    while True:
        answer = input("⚠️  Put First_Generation to True during adjustment. Continue with First_Generation = True? (yes/no): ").strip().lower()
        if answer in ("yes", "y"):
            return True
        elif answer in ("no", "n"):
            return False
        else:
            print("Please enter 'yes' or 'no'.")

def delete_file_if_not_first_generation(file_path):
    """
    Deletes the All_combination before start first loop.
    """
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception as e:
            print(f"Error deleting file: {e}")
    else:
        print(f"No file to delete at: {file_path}")

def process_json_file(input_json_file):
    """Processes the JSON file to extract probabilities and save them to a text file."""
    current_year = datetime.datetime.now().year
    week_number = datetime.datetime.now().isocalendar()[1]
    
    base_filename = os.path.basename(input_json_file)
    numeric_filename = ''.join(filter(str.isdigit, base_filename))
    
    output_folder = fr"C:\myRepo\SvenskaSpel\data\{current_year}\Week{week_number}"
    output_file = os.path.join(output_folder, f"{numeric_filename}.txt")
    os.makedirs(output_folder, exist_ok=True)
    
    try:
        with open(input_json_file, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        logging.error(f"Error reading JSON file: {e}")
        return None, None
    
    all_rows = []
    prob_table = []
    responses = data.get("responses", [])
    if not isinstance(responses, list):
        logging.error("Unexpected JSON structure: 'responses' is missing or not a list")
        return None, None
    
    for response in responses:
        draw_events = response.get("draw", {}).get("drawEvents", [])
        for event in draw_events:
            values = event.get("betMetrics", {}).get("values", [])
            row_data = {"1": "-", "X": "-", "2": "-"}
            for entry in values:
                outcome = entry.get("outcome")
                if outcome in row_data:
                    raw_value = entry.get("distribution", {}).get("distribution", None)
                    if raw_value is not None:
                        row_data[outcome] = float(raw_value) / 100
            
            all_rows.append(f"{row_data['1']:.2f}\t{row_data['X']:.2f}\t{row_data['2']:.2f}")
            prob_table.append([row_data['1'], row_data['X'], row_data['2']])
    
    with open(output_file, "w", encoding="utf-8") as file:
        file.write("\n".join(all_rows))
    
    logging.info(f"Distribution table saved at: {output_file}")
    return prob_table, output_file

def interactive_table(prob_table):
    """Creates an interactive table for selecting exclusions, with row and column headers."""
    root = tk.Tk()
    root.title("Select Elements to Exclude")

    rows, cols = len(prob_table), len(prob_table[0])
    buttons = [[None for _ in range(cols)] for _ in range(rows)]
    excluded = set()

    col_headers = ["1", "X", "2"]

    def toggle_exclusion(r, c):
        if (r, c) in excluded:
            excluded.remove((r, c))
            buttons[r][c].config(bg="lightgray")
        else:
            excluded.add((r, c))
            buttons[r][c].config(bg="red")

    # Create column headers
    for c in range(cols):
        label = tk.Label(root, text=col_headers[c], font=('Arial', 10, 'bold'), bg="white", width=6, height=2)
        label.grid(row=0, column=c+1, padx=2, pady=2)

    # Create row headers and buttons
    for r in range(rows):
        # Row header
        label = tk.Label(root, text=str(r+1), font=('Arial', 10, 'bold'), bg="white", width=4, height=2)
        label.grid(row=r+1, column=0, padx=2, pady=2)

        for c in range(cols):
            btn = tk.Button(root, text=f"{prob_table[r][c]:.2f}", bg="lightgray", width=6, height=2)
            btn.grid(row=r+1, column=c+1, padx=2, pady=2)
            btn.config(command=lambda r=r, c=c: toggle_exclusion(r, c))
            buttons[r][c] = btn

    def submit():
        root.destroy()

    submit_btn = tk.Button(root, text="Done", command=submit, bg="green", width=10, height=2)
    submit_btn.grid(row=rows+1, column=0, columnspan=cols+1, pady=5)

    root.mainloop()
    return excluded

def fix_equal_probs(prob_table, eps=0.001):
    new_table = []

    for row in prob_table:
        row = row.copy()  # avoid modifying original
        if row[0] == row[1]:
            row[1] += eps
        elif row[0] == row[2]:
            row[2] += eps
        elif row[1] == row[2]:
            row[2] += eps
        new_table.append(row)

    return new_table

def generate_combinations(prob_table, excluded, factor, threshold, First_Generation,weight):
    """Finds valid probability combinations within given range, returns symbol tuples, and saves to file."""
    valid_combinations = []
    lower_bound = factor * (1 - threshold)
    upper_bound = factor * (1 + threshold)

    filtered_table = []
    for r in range(len(prob_table)):
        filtered_table.append([
            prob_table[r][c] for c in range(len(prob_table[r])) if (r, c) not in excluded
        ])

    prod_min_prob_table = np.prod([min(row) for row in prob_table])
    prod_max_prob_table = np.prod([max(row) for row in prob_table])

    symbol_map = {0: "1", 1: "X", 2: "2"}

    for combination in itertools.product(*filtered_table):
        prod = np.prod(combination)
        normalized_prod = (prod - prod_min_prob_table) / (prod_max_prob_table - prod_min_prob_table)

        if lower_bound <= normalized_prod <= upper_bound:
            label_combo = []
            for r, val in enumerate(combination):
                c = prob_table[r].index(val)  # Find original column index
                label_combo.append(symbol_map[c])
            valid_combinations.append(tuple(label_combo))

    # Prepare file path
    current_year = datetime.datetime.now().year
    week_number = datetime.datetime.now().isocalendar()[1]
    output_dir = fr"C:\myRepo\SvenskaSpel\data\{current_year}\Week{week_number}"
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "All_combinations.txt")
    # Check if weight <= 7 and len(valid_combinations) >= 10
    if weight is not None and weight <= 5 and len(valid_combinations) >= 10:
        return []  # Return an empty list, meaning nothing was saved
    
    # Decide write mode based on First_Generation
    write_mode = "w" if First_Generation else "a"

    # Write or append combinations to file
    with open(output_file, write_mode) as f:
        f.writelines(",".join(combo) + "\n" for combo in valid_combinations)
    
    if First_Generation:
        delete_file_if_not_first_generation(output_file)

    return valid_combinations


# Example usage:
# New flag First_Generation change to false to keep all combinations do it only when adjustment is done
First_Generation = ask_first_generation() #put true to clean file
current_date = datetime.datetime.now()
draw_number = calculate_week_number (current_date)
#draw_number = 4887
json_file = generate_draw_json(draw_number)
prob_table_raw, txt_output_path = process_json_file(json_file)
len_valid_combos = 0
prob_table=fix_equal_probs(prob_table_raw)

isManual = False
################# manual bets ##################
if isManual:
    # paste your bets
    path_manual = r"C:\myRepo\SvenskaSpel\data\2026\Week26\4959_manual.txt"
    prob_table = []
    with open(path_manual, "r") as f:
        for line in f:
            if line.strip():
                prob_table.append([float(x) for x in line.split()])
    print(prob_table)

if prob_table:
    # Very important to input 1 or 2! Never choose X

    #excluded = interactive_table(prob_table)
    #print (excluded)
    # use print output to not type again comment interactive table
    excluded =  {(6, 2), (4, 0), (12, 0), (9, 2), (3, 0), (11, 2), (10, 0), (7, 2), (2, 2), (8, 2), (5, 2), (0,2), (1,1), (1,2) }

    factors_file = r"C:\myRepo\SvenskaSpel\Distribution_Factor\2026\Week7\Distribution_Factor_merged.txt"

    with open(factors_file, "r") as f:
        for line in f:
            if not line.strip():
                continue  # skip empty lines
            try:
                factor_str, weight_str = line.strip().split()
                factor = float(factor_str)
                weight = int(weight_str)
                threshold = 0
                 #temp solution
                #if factor < 0.00236:
                #    continue  # skip factors above threshold
                # skip all weight =1
                #if weight!=1:
                    
                if factor > 0.056:
                    continue  # skip factors above threshold
                else:
                    if (weight >= 15):
                        # enough 0.035
                        threshold = 0.035
                    elif weight >= 9:
                        # to get big win set to 0.09
                        threshold = 0.09
                    elif weight >= 5:
                        # to get big win set to 0.09
                        threshold = 0.004
                
                len_valid_combos += len(generate_combinations(
                    prob_table,
                    excluded,
                    factor=factor,
                    threshold=threshold,
                    First_Generation = First_Generation,
                    weight=weight
                        ))
            except ValueError:
                print(f"Skipping malformed line: {line.strip()}")
   
    #valid_combos = generate_combinations(prob_table, excluded, factor=0.004500, threshold=0.025, First_Generation=True)
    #print (valid_combos)
    #print (prob_table)
    print ("number_of_combinations",len_valid_combos)
    #process_and_save_combos(valid_combos) // works nice save combination and .txt with max 32 combinations

