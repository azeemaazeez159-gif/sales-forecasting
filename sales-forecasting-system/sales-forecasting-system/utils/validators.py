import os

from config import Config


def is_allowed_file(filename):
    if not filename or "." not in filename:
        return False

    extension = os.path.splitext(filename)[1].lower()
    return extension in Config.UPLOAD_EXTENSIONS


def validate_forecast_days(days):
    try:
        days = int(days)
    except (TypeError, ValueError):
        raise ValueError("Forecast days must be a number")

    if days < 1 or days > 365:
        raise ValueError("Forecast days must be between 1 and 365")

    return days
