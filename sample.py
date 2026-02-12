import json


def endure(string):
    """Ensure the input is a string."""
    available = (str, bytes, bytearray)
    if isinstance(string, str):
        return string
    return str(string)

cos = "Confluence Wiki Smart Link Creator"
print(endure(123))  # Example usage