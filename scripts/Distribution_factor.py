import os
import datetime
from utilita.Get_fetching_number import calculate_week_number
from utilita.Generate_json import generate_draw_json
from utilita.Proccess_json_counter import process_json

def Distribution_Factor():
    # Get current year and week number dynamically
    current_year = datetime.datetime.now().year
    week_number = datetime.datetime.now().isocalendar()[1]

    # Get file draw_number based on current date
    current_date = datetime.datetime.now()
    draw_number = calculate_week_number(current_date)  # e.g., "Week7"

    # Construct output folder and output file draw_number
    output_folder = fr"C:\myRepo\svenskaspelForAlignerr\Distribution_Factor\{current_year}\Week{week_number}"
    os.makedirs(output_folder, exist_ok=True)

    # Construct output file path
    output_file_path = os.path.join(output_folder, "Distribution_Factor.txt")

    skipped_json_count = 0  # Initialize the skipped JSON counter

    # Open file in append mode
    with open(output_file_path, "a", encoding="utf-8") as output_file:
        for n in range(650):  # Loop over the past 15 draws excluding skiped +23 weeks (~3 years)
            json_file_path = generate_draw_json(draw_number - n)  # Generate JSON

            if json_file_path:  # Ensure JSON was created successfully
                result_counters, skipped = process_json(json_file_path)  # Process JSON
                
                # Track skipped JSON files
                skipped_json_count += skipped
                
                if result_counters is not None:  # Only write if data is valid
                    for normalized_actual, count in result_counters.items():
                        output_file.write(f"{normalized_actual}\t{count}\n")

    # Print the total number of skipped JSON files
    print(f"\nTotal skipped JSON files: {skipped_json_count}")

    # Print the path of the output file
    print(f"\nDistribution Factor file saved at: {output_file_path}")



if __name__ == "__main__":
    Distribution_Factor()
