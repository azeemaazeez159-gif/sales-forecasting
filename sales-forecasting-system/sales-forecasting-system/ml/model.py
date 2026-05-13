from datetime import timedelta

import numpy as np

from ml.feature_engineering import add_time_index


MODEL_NAME = "Auto-Selected Forecast"
LINEAR_MODEL = "Linear Trend Forecast"
MOVING_AVERAGE_MODEL = "Moving Average Forecast"
WEIGHTED_MOVING_AVERAGE_MODEL = "Weighted Moving Average Forecast"
SEASONAL_NAIVE_MODEL = "Weekly Seasonal Naive Forecast"


def _prediction_rows(last_date, values):
    return [
        {
            "date": last_date + timedelta(days=step),
            "predicted_sales": float(round(max(0, value), 2)),
        }
        for step, value in enumerate(values, start=1)
    ]


def _moving_average_forecast(dataframe, days):
    window = min(7, len(dataframe))
    average_sales = float(dataframe["sales"].tail(window).mean())
    last_date = dataframe["date"].max().date()
    return _prediction_rows(last_date, [average_sales] * days)


def _weighted_moving_average_forecast(dataframe, days):
    window = min(7, len(dataframe))
    recent_sales = dataframe["sales"].tail(window).to_numpy(dtype=float)
    weights = np.arange(1, len(recent_sales) + 1, dtype=float)
    weighted_average = float(np.average(recent_sales, weights=weights))
    last_date = dataframe["date"].max().date()
    return _prediction_rows(last_date, [weighted_average] * days)


def _linear_trend_forecast(dataframe, days):
    if len(dataframe) < 3:
        return _moving_average_forecast(dataframe, days)

    df = add_time_index(dataframe)
    x_values = df["day_index"].to_numpy(dtype=float)
    y_values = df["sales"].to_numpy(dtype=float)

    slope, intercept = np.polyfit(x_values, y_values, 1)
    last_index = int(x_values.max())
    last_date = df["date"].max().date()
    values = [intercept + slope * (last_index + step) for step in range(1, days + 1)]
    return _prediction_rows(last_date, values)


def _seasonal_naive_forecast(dataframe, days):
    if len(dataframe) < 7:
        return _moving_average_forecast(dataframe, days)

    seasonal_values = dataframe["sales"].tail(7).to_numpy(dtype=float)
    last_date = dataframe["date"].max().date()
    values = [seasonal_values[(step - 1) % len(seasonal_values)] for step in range(1, days + 1)]
    return _prediction_rows(last_date, values)


MODEL_REGISTRY = {
    LINEAR_MODEL: _linear_trend_forecast,
    MOVING_AVERAGE_MODEL: _moving_average_forecast,
    WEIGHTED_MOVING_AVERAGE_MODEL: _weighted_moving_average_forecast,
    SEASONAL_NAIVE_MODEL: _seasonal_naive_forecast,
}


def forecast_sales(dataframe, days=30, model_name=LINEAR_MODEL):
    if dataframe.empty:
        raise ValueError("No sales data available for forecasting")

    model = MODEL_REGISTRY.get(model_name)
    if model is None:
        raise ValueError(f"Unknown forecasting model: {model_name}")

    return model(dataframe, days)
