import os
from datetime import datetime

from werkzeug.utils import secure_filename


def ensure_directories(*directories):
    for directory in directories:
        os.makedirs(directory, exist_ok=True)


def build_saved_filename(original_filename):
    safe_name = secure_filename(original_filename)
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"{timestamp}_{safe_name}"
