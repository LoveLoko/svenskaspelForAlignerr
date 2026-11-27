import numpy as np
from itertools import combinations

def calculate_total_product(matrix, chosen_indices):
    chosen_indicator = [[0] * 3 for _ in range(13)]  # Initialize 3x13 matrix of 0s
    for index in chosen_indices:
        row = index // 3
        col = index % 3
        chosen_indicator[row][col] = 1
    
    # Calculate row-by-row outputs
    row_outputs = []
    for row, chosen_row in zip(matrix, chosen_indicator):
        # Identify unchosen elements in the current row
        unchosen_elements = [element for element, chosen in zip(row, chosen_row) if chosen == 0]
        
        # Calculate row output as 1 - (sum of unchosen elements)
        row_output = 1 - sum(unchosen_elements)
        row_outputs.append(row_output)
    
    # Total product of the matrix is the product of each row output
    total_product = np.prod(row_outputs)
    return total_product, chosen_indicator

def find_best_combination(matrix, n):
    # Start by selecting the highest element in each row
    initial_chosen_indices = []
    remaining_elements = []
    
    for row_idx, row in enumerate(matrix):
        max_element_idx = np.argmax(row)
        initial_chosen_indices.append(row_idx * 3 + max_element_idx)
        
        # Add remaining elements in the row to the pool of options for further selection
        for col_idx in range(3):
            if col_idx != max_element_idx:
                remaining_elements.append(row_idx * 3 + col_idx)
    
    # Calculate how many more elements we need to choose
    additional_elements_needed = n - 13
    best_total_product = -1
    best_chosen_indicator = None
    
    # Generate combinations of the remaining elements to complete the selection to `n`
    for additional_indices in combinations(remaining_elements, additional_elements_needed):
        chosen_indices = initial_chosen_indices + list(additional_indices)
        total_product, chosen_indicator = calculate_total_product(matrix, chosen_indices)
        
        # Update if we find a better total product
        if total_product > best_total_product:
            best_total_product = total_product
            best_chosen_indicator = chosen_indicator
    
    return best_total_product, best_chosen_indicator

def read_matrices_from_file(file_path, n, output_path):
    with open(file_path, 'r') as file:
        lines = file.readlines()
    
    matrix_results = []
    current_matrix = []

    with open(output_path, 'w') as output_file:
        for line in lines:
            # Skip empty lines and parse only numbers
            if line.strip():
                row = list(map(float, line.strip().split()))
                if len(row) == 3:  # Ensure it's a row with exactly 3 columns
                    current_matrix.append(row)
        
        # Process the matrix (assuming the whole file is one large matrix)
        if current_matrix:
            best_total_product, best_chosen_indicator = find_best_combination(current_matrix, n)
            matrix_results.append({
                "total_product": best_total_product
            })
            # Write results for the matrix
            for row in best_chosen_indicator:
                output_file.write("\t".join(map(str, row)) + "\n")
            output_file.write("\n")

    return matrix_results