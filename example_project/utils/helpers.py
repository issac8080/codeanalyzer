"""
Utility helper functions used across the application.
"""


def format_response(data, status_code=200):
    """Format API response."""
    return {
        "data": data,
        "status": status_code,
        "success": status_code < 400
    }


def validate_input(data, required_fields):
    """Validate input data."""
    for field in required_fields:
        if field not in data:
            raise ValueError(f"Missing required field: {field}")
    return True


def calculate_hash(text):
    """Calculate hash of text."""
    import hashlib
    return hashlib.sha256(text.encode()).hexdigest()
