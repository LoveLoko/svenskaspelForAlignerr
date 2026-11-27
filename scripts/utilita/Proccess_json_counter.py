import json
import numpy as np

def process_json(file_path):
    # Dynamic counter dictionary (created as needed)
    result_counters = {}

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        responses = data.get("responses", [])
        all_max, all_min, all_actual = [], [], []
        skip_json = False  # Flag to indicate whether to skip the whole JSON

        for response in responses:
            draw = response.get("draw", {})
            draw_events = draw.get("drawEvents", [])

            for event in draw_events:
                bet_metrics = event.get("betMetrics", {})
                values = bet_metrics.get("values", [])

                # Temporary dictionary for this row
                row_data = {"1": "-", "X": "-", "2": "-"}  # Default to "-"
                
                for entry in values:
                    outcome = entry.get("outcome")
                    if outcome in row_data:
                        raw_value = entry.get("distribution", {}).get("distribution", None)
                        if raw_value is not None:
                            row_data[outcome] = round(float(raw_value) / 100, 9)  # Precision 1e-9

                # Extract match results from participants
                match = event.get("match", {})
                participants = match.get("participants", [])

                home_result = None
                away_result = None

                if isinstance(participants, list):  
                    for participant in participants:
                        if isinstance(participant, dict) and "result" in participant:
                            if participant.get("type") == "home":
                                home_result = participant["result"]
                            elif participant.get("type") == "away":
                                away_result = participant["result"]

                # Ensure home/away results are valid
                if home_result is not None and away_result is not None:
                    try:
                        home_result = int(home_result)
                        away_result = int(away_result)

                        # Determine actual match outcome
                        if home_result > away_result:
                            actual_result = "1"
                        elif home_result == away_result:
                            actual_result = "X"
                        else:
                            actual_result = "2"
                    except ValueError:
                        print(f"Warning: Non-numeric result found (Home: {home_result}, Away: {away_result}). Skipping JSON file.")
                        skip_json = True
                        break  # Stop processing this JSON completely
                else:
                    print(f"Warning: Missing result for home/away team. Skipping JSON file.")
                    skip_json = True
                    break  # Stop processing this JSON completely

                # Validate actual_result exists in row_data
                if actual_result not in row_data:
                    print(f"Warning: Unexpected result '{actual_result}' found. Skipping JSON file.")
                    skip_json = True
                    break  

                # Append values to lists for calculations
                all_max.append(max(row_data.values()))
                all_min.append(min(row_data.values()))
                all_actual.append(row_data[actual_result])

        # Skip the entire JSON file if necessary
        if skip_json:
            print(f"Skipping JSON file: {file_path}")
            return None, 1  # Return `None` for counters and count this JSON as skipped

        # Ensure we have exactly 13 values per category
        if len(all_max) != 13 or len(all_min) != 13 or len(all_actual) != 13:
            print("Error: Expected 13 matches but found different count. Skipping JSON file.")
            return None, 1  # Count this JSON as skipped

        # Compute products
        max_product = np.prod(all_max)
        min_product = np.prod(all_min)
        actual_product = np.prod(all_actual)

        # Normalize actual result and round to 9 decimal places
        normalized_actual = round((actual_product - min_product) / (max_product - min_product), 9)

        # **Dynamically create counter**
        if normalized_actual in result_counters:
            result_counters[normalized_actual] += 1
        else:
            result_counters[normalized_actual] = 1

        return result_counters, 0  # Return counter and indicate no skipped files

    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return None, 1  # Return `None` and count this as a skipped JSON
    
def process_json_noOfDraws(file_path):
    # Dynamic counter dictionary (created as needed)
    skip_json = False  # Flag to indicate whether to skip the whole JSON
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
            
            drawCounterPerEven = 0 # number of draws per file

            responses = data.get("responses", [])
            for response in responses:
                draw = response.get("draw", {})
                draw_events = draw.get("drawEvents", [])

                for event in draw_events:

                    # Extract match results from participants
                    match = event.get("match", {})
                    participants = match.get("participants", [])

                    home_result = None
                    away_result = None

                    if isinstance(participants, list):  
                        for participant in participants:
                            if isinstance(participant, dict) and "result" in participant:
                                if participant.get("type") == "home":
                                    home_result = participant["result"]
                                elif participant.get("type") == "away":
                                    away_result = participant["result"]

                    # Ensure home/away results are valid
                    if home_result is not None and away_result is not None:
                        try:
                            home_result = int(home_result)
                            away_result = int(away_result)

                            # Determine actual match outcome
                            if home_result == away_result:
                                drawCounterPerEven += 1

                        except ValueError:
                            print(f"Warning: Non-numeric result found (Home: {home_result}, Away: {away_result}). Skipping JSON file.")
                            skip_json = True
                            break  # Stop processing this JSON completely
                    else:
                        print(f"Warning: Missing result for home/away team. Skipping JSON file.")
                        skip_json = True
                        break  # Stop processing this JSON completely
        # Skip the entire JSON file if necessary
        if skip_json:
            print(f"Skipping JSON file: {file_path}")
            return None, 1  # Return `None` for counters and count this JSON as skipped

        return drawCounterPerEven, 0 # Return counter and indicate no skipped files

    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return None, 1  # Return `None` and count this as a skipped JSON