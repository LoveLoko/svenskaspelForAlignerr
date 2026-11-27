import json
import os
import datetime
import logging

def process_json_file(input_json_file):
    """
    Processes the given JSON file, extracts relevant data, and saves it as a text file.
    
    Args:
        input_json_file (str): Path to the input JSON file.
    Returns:
        None
    """
    # Configure logging
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    
    # Get current year and week number dynamically
    current_year = datetime.datetime.now().year
    week_number = datetime.datetime.now().isocalendar()[1]
    
    # Extract numeric part from the JSON file name
    base_filename = os.path.basename(input_json_file)
    numeric_filename = ''.join(filter(str.isdigit, base_filename))  # Keep only numeric characters
    
    # Construct dynamic output folder and output file name
    output_folder = fr"C:\myRepo\svenskaspelForAlignerr\data\{current_year}\Week{week_number}"
    output_file = os.path.join(output_folder, f"{numeric_filename}.txt")
    
    # Ensure the output directory exists
    os.makedirs(output_folder, exist_ok=True)
    
    # Read JSON data with error handling
    try:
        with open(input_json_file, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        logging.error(f"File not found: {input_json_file}")
        return
    except json.JSONDecodeError:
        logging.error(f"Invalid JSON format in {input_json_file}")
        return
    
    # Initialize a list to store all rows
    all_rows = []
    
    # Process "responses" (list)
    responses = data.get("responses", [])
    if not isinstance(responses, list):
        logging.error("Unexpected JSON structure: 'responses' is missing or not a list")
        return
    
    for response in responses:
        draw = response.get("draw", {})  # "draw" is a dictionary
        draw_events = draw.get("drawEvents", [])  # "drawEvents" is a list
        
        for event in draw_events:
            bet_metrics = event.get("betMetrics", {})  # "betMetrics" is a dictionary
            values = bet_metrics.get("values", [])  # "values" is a list
            
            # Temporary dictionary for this row
            row_data = {"1": "-", "X": "-", "2": "-"}  # Default to "-" if missing
            
            for entry in values:
                outcome = entry.get("outcome")
                if outcome in row_data:
                    raw_value = entry.get("distribution", {}).get("distribution", None)
                    if raw_value is not None:
                        row_data[outcome] = f"{float(raw_value) / 100:.2f}"
            
            # Add this row as a formatted string
            all_rows.append(f"{row_data['1']}\t{row_data['X']}\t{row_data['2']}")
    
    # Write the extracted data to a text file
    with open(output_file, "w", encoding="utf-8") as file:
        file.write("\n".join(all_rows))  # Only data, no header row
    
    logging.info(f"Distribution table saved at: {output_file}")
