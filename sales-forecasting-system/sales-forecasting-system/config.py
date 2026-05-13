import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "sales-forecasting-dev-key")

    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
    DB_NAME = os.environ.get("DB_NAME", "sales_forecasting")

    RAW_DATA_DIR = os.path.join("data", "raw")
    PROCESSED_DATA_DIR = os.path.join("data", "processed")
    UPLOAD_EXTENSIONS = {".csv"}
