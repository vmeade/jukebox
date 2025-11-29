import os
import re

def get_next_filename(base_name="ai_composition", extension="json"):
    """
    Checks the current directory for files matching base_name_XXX.extension
    and returns the next available filename (e.g., ai_composition_003.json).
    """
    
    # Define the pattern to look for, e.g., 'ai_composition_001.json'
    pattern = re.compile(rf"{base_name}_(\d+)\.{extension}")
    max_num = 0
    
    # List files in the current directory
    for filename in os.listdir('.'):
        match = pattern.match(filename)
        if match:
            # Found a match, get the number and find the max
            current_num = int(match.group(1))
            if current_num > max_num:
                max_num = current_num

    # The next number is max_num + 1
    next_num = max_num + 1
    
    # Format the number with leading zeros (e.g., 1 -> 001)
    new_filename = f"{base_name}_{next_num:03d}.{extension}"
    
    return new_filename

# Example usage (for testing outside of the main script):
# print(get_next_filename())