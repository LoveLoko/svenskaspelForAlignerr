import numpy as np
import datetime
import matplotlib.pyplot as plt

def load_data(file_path):
    # Load file and sort by first column
    data = np.loadtxt(file_path)
    data = data[data[:, 0].argsort()]
    return data

def merge_close_values(data, threshold=0.05):
    merged_data = []
    current_value, current_count = data[0]
    
    for i in range(1, len(data)):
        next_value, next_count = data[i]
        
        if next_value <= current_value * (1 + threshold):  # Check if within +5%
            # Merge by averaging values and summing counts
            total_count = current_count + next_count
            current_value = (current_value * current_count + next_value * next_count) / total_count
            current_count = total_count
        else:
            # Store merged value and move to next
            merged_data.append([current_value, current_count])
            current_value, current_count = next_value, next_count
    
    # Append last merged value
    merged_data.append([current_value, current_count])
    
    return np.array(merged_data)

def save_data(data, output_path):
    np.savetxt(output_path, data, fmt="%.6f %d")

def plot_data(data):
    plt.figure(figsize=(8, 6))
    plt.plot(data[:, 0], data[:, 1], marker='o', linestyle='-', color='b')
    plt.xlabel("First Column (X)")
    plt.ylabel("Second Column (Y)")
    plt.title("Merged Data Plot")
    plt.grid(True)
    plt.show()

def main():
    current_year = datetime.datetime.now().year
    week_number = datetime.datetime.now().isocalendar()[1]
    input_file = fr"C:\myRepo\svenskaspelForAlignerr\Distribution_Factor\{current_year}\Week{week_number}\Distribution_Factor.txt"
    output_file = fr"C:\myRepo\svenskaspelForAlignerr\Distribution_Factor\{current_year}\Week{week_number}\Distribution_Factor_merged.txt"
    
    data = load_data(input_file)
    merged_data = merge_close_values(data)
    save_data(merged_data, output_file)
    
    print(f"Output file saved successfully: {output_file}")
    plot_data(merged_data)

# Example usage
main()
 