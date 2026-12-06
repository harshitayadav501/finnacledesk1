"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern matches E or e followed by exactly 3 digits, with word boundaries
    pattern = r'\b[Ee]\d{3}\b'
    found_ids = re.findall(pattern, text)
    
    # Convert asker_id to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID differs from the asker's
    for staff_id in found_ids:
        if staff_id.upper() != asker_id_upper:
            return {
                "title": "Access denied",
                "reason": "You can only view your own information."
            }
    
    # No other employee IDs found
    return None
