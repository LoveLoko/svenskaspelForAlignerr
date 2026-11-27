from datetime import datetime, timedelta

# Function to calculate the week number and its associated value
def calculate_week_number(date):
    # Starting number for Year 2025, Week 1
    start_number = 4882
    
    # The base starting date: Jan 1, 2025 is Week 1, so we will calculate the first day of Week 1
    start_date = datetime(2025, 1, 1)
    
    # Ensure that the start date is a Monday (the first day of the first week of the year)
    while start_date.weekday() != 0:  # Monday
        start_date -= timedelta(days=1)
    
    # Calculate the week number difference from the start date
    delta_weeks = (date - start_date).days // 7
    
    # Special handling for Week 52, where we split it into two parts
    year = date.year
    week = date.isocalendar()[1]  # Get ISO week number
    
    if year < 2025:
        # If the date falls in Year 2024, Week 52
        if week == 52:
            if date.weekday() >= 3:  # Thursday (weekday 3) to Sunday (weekday 6)
                week_number = start_number + delta_weeks - 1  # Week 52 (Thu-Sun) gets one less number
            else:  # Monday (weekday 0) to Wednesday (weekday 2)
                week_number = start_number + delta_weeks - 2  # Week 52 (Mon-Wed) gets one more less number
        else:
            week_number = start_number + delta_weeks - 1
    else:
        week_number = start_number + delta_weeks
    
    return week_number
