"""
Input validation utilities
"""
import re
from datetime import datetime


def validate_name(name):
    """Validate first or last name."""
    name = name.strip()
    if not name:
        return False, "Name cannot be empty."
    if len(name) < 2:
        return False, "Name must be at least 2 characters."
    if not re.match(r"^[a-zA-ZÀ-ÿ\s'-]+$", name):
        return False, "Name can only contain letters, spaces, hyphens, and apostrophes."
    return True, ""


def validate_date(date_str):
    """Validate date format (YYYY-MM-DD)."""
    date_str = date_str.strip()
    if not date_str:
        return False, "Birth date cannot be empty."
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        if dt > datetime.now():
            return False, "Birth date cannot be in the future."
        if dt.year < 1900:
            return False, "Birth date year must be after 1900."
        return True, ""
    except ValueError:
        return False, "Invalid date format. Use YYYY-MM-DD (e.g., 1990-05-15)."


def validate_birth_place(place):
    """Validate birth place."""
    place = place.strip()
    if not place:
        return False, "Birth place cannot be empty."
    if len(place) < 2:
        return False, "Birth place must be at least 2 characters."
    return True, ""


def validate_phone(phone):
    """Validate phone number."""
    phone = phone.strip()
    if not phone:
        return False, "Phone number cannot be empty."
    # Allow formats: +213XXXXXXXXX, 0XXXXXXXXX, digits only
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    if not re.match(r'^(\+?\d{8,15})$', cleaned):
        return False, "Invalid phone number. Must be 8-15 digits (e.g., +213555123456)."
    return True, ""


def validate_all_fields(first_name, last_name, birth_date, birth_place, phone):
    """Validate all user fields at once. Returns (is_valid, errors_dict)."""
    errors = {}

    ok, msg = validate_name(first_name)
    if not ok:
        errors["first_name"] = msg

    ok, msg = validate_name(last_name)
    if not ok:
        errors["last_name"] = msg

    ok, msg = validate_date(birth_date)
    if not ok:
        errors["birth_date"] = msg

    ok, msg = validate_birth_place(birth_place)
    if not ok:
        errors["birth_place"] = msg

    ok, msg = validate_phone(phone)
    if not ok:
        errors["phone_number"] = msg

    return len(errors) == 0, errors
