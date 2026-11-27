import os
import datetime

def main():
    # Ask for user input
    user_input = input("Enter 13 elements separated by commas (e.g., 1,2,X,...): ")
    user_input = [x.strip().upper() for x in user_input.split(",")]

    if len(user_input) != 13 or not all(x in {"1", "2", "X"} for x in user_input):
        print("Invalid input. Make sure it's 13 elements, only '1', '2', or 'X'.")
        return

    # Dynamic file path
    current_year = datetime.datetime.now().year
    current_week = True  # Put False if testing previons week's data

    if current_week:
        week_number = datetime.datetime.now().isocalendar()[1]
        output_dir = fr"C:\myRepo\svenskaspelForAlignerr\data\{current_year}\Week{week_number}"
    else:
        week_number = datetime.datetime.now().isocalendar()[1] - 1
        output_dir = fr"C:\myRepo\svenskaspelForAlignerr\data\{current_year}\Week{week_number}"

    file_path = os.path.join(output_dir, "All_combinations_postTreated.txt")

    # Initialize counters and trackers
    match_counters = [0] * 14
    highest_match = -1
    best_matching_lines = []

    try:
        with open(file_path, "r") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue  # Skip empty lines

                line_elements = [x.strip().upper() for x in line.split(",")]
                if len(line_elements) != 13:
                    print(f"Skipping line (wrong length): {line}")
                    continue

                # Count matches
                match_count = sum(1 for a, b in zip(user_input, line_elements) if a == b)
                match_counters[match_count] += 1

                # Track best match(es)
                if match_count > highest_match:
                    highest_match = match_count
                    best_matching_lines = [line]
                elif match_count == highest_match:
                    best_matching_lines.append(line)

        # Print match summary
        print("\nMatch counts:")
        for i, count in enumerate(match_counters):
            print(f"{i} matches: {count} line(s)")

        # Print lines with highest matches
        print(f"\nLine(s) with highest match count ({highest_match} matches):")
        for matching_line in best_matching_lines:
            print(matching_line)

    except FileNotFoundError:
        print(file_path)
        print("File not found. Please check the path and try again.")

if __name__ == "__main__":
    main()
