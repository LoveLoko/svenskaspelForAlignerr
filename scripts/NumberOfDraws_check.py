import os
import datetime
from collections import defaultdict
from utilita.Get_fetching_number import calculate_week_number
from utilita.Generate_json import generate_draw_json
from utilita.Proccess_json_counter import process_json_noOfDraws

def noOfDraws_check():
    # Get current year and week number dynamically
    current_year = datetime.datetime.now().year
    week_number = datetime.datetime.now().isocalendar()[1]
    global_counter = defaultdict(int)

    # Get file draw_number based on current date
    current_date = datetime.datetime.now()
    draw_number = calculate_week_number(current_date)  # e.g., "Week7"

    # Construct output folder and output file draw_number
    output_folder = fr"C:\myRepo\svenskaspelForAlignerr\Distribution_Factor\{current_year}\Week{week_number}"
    os.makedirs(output_folder, exist_ok=True)

    # Construct output file path
    output_file_path = os.path.join(output_folder, "number_of_draws.txt")

    skipped_json_count = 0  # Initialize the skipped JSON counter

    # Open file in append mode
    with open(output_file_path, "w", encoding="utf-8") as output_file:
        for n in range(650):  # ~3 years
            json_file_path = generate_draw_json(draw_number - n)

            if not json_file_path:
                continue

            draw_count, skipped = process_json_noOfDraws(json_file_path)

            skipped_json_count += skipped

            if skipped or draw_count is None:
                continue

            # ✅ THIS is the key line
            global_counter[draw_count] += 1

        # ✅ Write FINAL distribution
        for draw_count in sorted(global_counter):
            output_file.write(f"{draw_count}\t{global_counter[draw_count]}\n")

    # Print the total number of skipped JSON files
    print(f"\nTotal skipped JSON files: {skipped_json_count}")

    # Print the path of the output file
    print(f"\nDistribution Factor file saved at: {output_file_path}")

if __name__ == "__main__":
    noOfDraws_check()
