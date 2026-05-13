import mysql.connector
from config import Config


def get_server_connection():
    return mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
    )


def get_db_connection():
    return mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
    )


def initialize_database(schema_path="database/schema.sql"):
    connection = get_server_connection()
    cursor = connection.cursor()

    with open(schema_path, "r", encoding="utf-8") as schema_file:
        statements = schema_file.read().split(";")

    for statement in statements:
        statement = statement.strip()
        if statement:
            cursor.execute(statement)

    connection.commit()
    cursor.close()
    connection.close()
    migrate_schema()


def _column_exists(cursor, table_name, column_name):
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM information_schema.columns
        WHERE table_schema = %s
          AND table_name = %s
          AND column_name = %s
        """,
        (Config.DB_NAME, table_name, column_name),
    )
    return cursor.fetchone()[0] > 0


def _add_column_if_missing(cursor, table_name, column_name, definition):
    if not _column_exists(cursor, table_name, column_name):
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}")


def migrate_schema():
    connection = get_db_connection()
    cursor = connection.cursor()

    _add_column_if_missing(cursor, "datasets", "original_filename", "VARCHAR(255)")
    _add_column_if_missing(cursor, "datasets", "row_count", "INT NOT NULL DEFAULT 0")
    _add_column_if_missing(cursor, "datasets", "uploaded_at", "TIMESTAMP NULL")

    if _column_exists(cursor, "datasets", "upload_date"):
        cursor.execute(
            """
            UPDATE datasets
            SET uploaded_at = upload_date
            WHERE uploaded_at IS NULL
            """
        )

    cursor.execute(
        """
        UPDATE datasets
        SET original_filename = filename
        WHERE original_filename IS NULL
        """
    )

    _add_column_if_missing(cursor, "sales_data", "sale_date", "DATE")
    if _column_exists(cursor, "sales_data", "date"):
        cursor.execute(
            """
            UPDATE sales_data
            SET sale_date = date
            WHERE sale_date IS NULL
            """
        )

    _add_column_if_missing(cursor, "predictions", "prediction_date", "DATE")
    _add_column_if_missing(cursor, "predictions", "predicted_sales", "DECIMAL(12, 2)")
    _add_column_if_missing(cursor, "predictions", "model_name", "VARCHAR(100)")

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS model_metrics (
            id INT AUTO_INCREMENT PRIMARY KEY,
            dataset_id INT NOT NULL,
            model_name VARCHAR(100) NOT NULL,
            mae DECIMAL(12, 2),
            rmse DECIMAL(12, 2),
            mape DECIMAL(12, 2),
            notes VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (dataset_id) REFERENCES datasets(id) ON DELETE CASCADE,
            INDEX idx_metrics_dataset (dataset_id)
        )
        """
    )

    connection.commit()
    cursor.close()
    connection.close()
