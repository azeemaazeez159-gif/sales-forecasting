from database.models import get_sales_data, replace_model_metrics, replace_predictions
from ml.feature_engineering import sales_rows_to_dataframe
from ml.metrics import calculate_accuracy_metrics
from ml.model import LINEAR_MODEL
from ml.train import train_and_forecast


def generate_and_store_predictions(dataset_id, days=30):
    sales_rows = get_sales_data(dataset_id)
    sales_df = sales_rows_to_dataframe(sales_rows)
    metrics = calculate_accuracy_metrics(sales_df)
    selected_model = metrics.get("model_name") or LINEAR_MODEL

    predictions = train_and_forecast(dataset_id, days, model_name=selected_model)
    replace_predictions(dataset_id, predictions, selected_model)
    replace_model_metrics(dataset_id, selected_model, metrics)

    return predictions, metrics
