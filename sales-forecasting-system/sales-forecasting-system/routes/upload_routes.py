from flask import Blueprint, render_template, request
from config import Config
from database.models import create_dataset, insert_sales_rows
from ml.preprocessing import load_and_preprocess
from utils.helpers import build_saved_filename, ensure_directories
from utils.validators import is_allowed_file

upload_bp = Blueprint('upload', __name__)

@upload_bp.route('/')
def upload_home():
    return render_template('upload.html')


def _save_preprocessed_dataset(filepath, stored_filename, original_filename):
    df = load_and_preprocess(filepath)
    dataset_id = create_dataset(stored_filename, original_filename, len(df))
    inserted_count = insert_sales_rows(dataset_id, df)
    return dataset_id, inserted_count


@upload_bp.route('/file', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return render_template('upload.html', error="No file field found")

    file = request.files['file']

    if file.filename == '':
        return render_template('upload.html', error="No file selected")

    if not is_allowed_file(file.filename):
        return render_template(
            'upload.html',
            error=f"Only .csv files are allowed. Selected file: {file.filename}",
        )

    ensure_directories(Config.RAW_DATA_DIR, Config.PROCESSED_DATA_DIR)
    saved_filename = build_saved_filename(file.filename)
    filepath = f"{Config.RAW_DATA_DIR}/{saved_filename}"
    file.save(filepath)

    try:
        dataset_id, inserted_count = _save_preprocessed_dataset(
            filepath,
            saved_filename,
            file.filename,
        )
    except Exception as e:
        return render_template('upload.html', error=f"Error in preprocessing: {str(e)}")

    return render_template(
        'upload.html',
        success=f"File '{file.filename}' uploaded successfully",
        dataset_id=dataset_id,
        inserted_count=inserted_count,
    )


@upload_bp.route('/sample', methods=['POST'])
def upload_sample_file():
    sample_filename = "sample_sales.csv"
    sample_path = f"{Config.RAW_DATA_DIR}/{sample_filename}"

    try:
        dataset_id, inserted_count = _save_preprocessed_dataset(
            sample_path,
            sample_filename,
            sample_filename,
        )
    except Exception as e:
        return render_template('upload.html', error=f"Sample upload failed: {str(e)}")

    return render_template(
        'upload.html',
        success=f"Sample file '{sample_filename}' loaded successfully",
        dataset_id=dataset_id,
        inserted_count=inserted_count,
    )
