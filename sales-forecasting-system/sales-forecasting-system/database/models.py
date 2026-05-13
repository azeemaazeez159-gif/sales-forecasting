from database.db_connection import get_db_connection


def create_dataset(filename, original_filename, row_count):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        INSERT INTO datasets (filename, original_filename, row_count)
        VALUES (%s, %s, %s)
        """,
        (filename, original_filename, row_count),
    )
    dataset_id = cursor.lastrowid
    connection.commit()
    cursor.close()
    connection.close()
    return dataset_id


def insert_sales_rows(dataset_id, dataframe):
    rows = [
        (dataset_id, row.date.date(), float(row.sales))
        for row in dataframe.itertuples(index=False)
    ]

    if not rows:
        return 0

    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.executemany(
        """
        INSERT INTO sales_data (dataset_id, sale_date, sales)
        VALUES (%s, %s, %s)
        """,
        rows,
    )
    connection.commit()
    inserted_count = cursor.rowcount
    cursor.close()
    connection.close()
    return inserted_count


def get_datasets():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT id, filename, original_filename, row_count, uploaded_at
        FROM datasets
        ORDER BY uploaded_at DESC
        """
    )
    datasets = cursor.fetchall()
    cursor.close()
    connection.close()
    return datasets


def get_dashboard_summary():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total_datasets FROM datasets")
    total_datasets = cursor.fetchone()["total_datasets"]

    cursor.execute("SELECT COUNT(*) AS total_sales_rows FROM sales_data")
    total_sales_rows = cursor.fetchone()["total_sales_rows"]

    cursor.execute("SELECT COUNT(*) AS total_predictions FROM predictions")
    total_predictions = cursor.fetchone()["total_predictions"]

    cursor.execute(
        """
        SELECT id, original_filename, row_count, uploaded_at
        FROM datasets
        ORDER BY uploaded_at DESC, id DESC
        LIMIT 1
        """
    )
    latest_dataset = cursor.fetchone()

    cursor.execute(
        """
        SELECT mm.dataset_id, d.original_filename, mm.model_name,
               mm.mae, mm.rmse, mm.mape, mm.created_at
        FROM model_metrics mm
        JOIN datasets d ON d.id = mm.dataset_id
        ORDER BY mm.created_at DESC
        LIMIT 1
        """
    )
    latest_metrics = cursor.fetchone()

    cursor.close()
    connection.close()

    return {
        "total_datasets": total_datasets,
        "total_sales_rows": total_sales_rows,
        "total_predictions": total_predictions,
        "latest_dataset": latest_dataset,
        "latest_metrics": latest_metrics,
    }


def get_dataset(dataset_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT id, filename, original_filename, row_count, uploaded_at
        FROM datasets
        WHERE id = %s
        """,
        (dataset_id,),
    )
    dataset = cursor.fetchone()
    cursor.close()
    connection.close()
    return dataset


def delete_dataset(dataset_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM predictions WHERE dataset_id = %s", (dataset_id,))
    cursor.execute("DELETE FROM model_metrics WHERE dataset_id = %s", (dataset_id,))
    cursor.execute("DELETE FROM sales_data WHERE dataset_id = %s", (dataset_id,))
    cursor.execute("DELETE FROM datasets WHERE id = %s", (dataset_id,))
    connection.commit()
    deleted_count = cursor.rowcount
    cursor.close()
    connection.close()
    return deleted_count


def get_sales_data(dataset_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT sale_date, sales
        FROM sales_data
        WHERE dataset_id = %s
        ORDER BY sale_date ASC
        """,
        (dataset_id,),
    )
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def replace_predictions(dataset_id, predictions, model_name):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM predictions WHERE dataset_id = %s", (dataset_id,))

    rows = [
        (dataset_id, item["date"], float(item["predicted_sales"]), model_name)
        for item in predictions
    ]
    if rows:
        cursor.executemany(
            """
            INSERT INTO predictions
                (dataset_id, prediction_date, predicted_sales, model_name)
            VALUES (%s, %s, %s, %s)
            """,
            rows,
        )

    connection.commit()
    cursor.close()
    connection.close()
    return len(rows)


def replace_model_metrics(dataset_id, model_name, metrics):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM model_metrics WHERE dataset_id = %s", (dataset_id,))
    cursor.execute(
        """
        INSERT INTO model_metrics (dataset_id, model_name, mae, rmse, mape, notes)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            dataset_id,
            model_name,
            metrics.get("mae"),
            metrics.get("rmse"),
            metrics.get("mape"),
            metrics.get("message"),
        ),
    )
    connection.commit()
    cursor.close()
    connection.close()


def get_model_metrics(dataset_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT model_name, mae, rmse, mape, notes, created_at
        FROM model_metrics
        WHERE dataset_id = %s
        ORDER BY created_at DESC
        LIMIT 1
        """,
        (dataset_id,),
    )
    metrics = cursor.fetchone()
    cursor.close()
    connection.close()
    return metrics


def get_predictions(dataset_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT prediction_date, predicted_sales, model_name, created_at
        FROM predictions
        WHERE dataset_id = %s
        ORDER BY prediction_date ASC
        """,
        (dataset_id,),
    )
    predictions = cursor.fetchall()
    cursor.close()
    connection.close()
    return predictions
