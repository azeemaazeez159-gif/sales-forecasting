from database.models import get_sales_data
from ml.feature_engineering import sales_rows_to_dataframe
from ml.model import LINEAR_MODEL, forecast_sales


def train_and_forecast(dataset_id, days=30, model_name=LINEAR_MODEL):
    rows = get_sales_data(dataset_id)
    dataframe = sales_rows_to_dataframe(rows)
    return forecast_sales(dataframe, days, model_name=model_name)
