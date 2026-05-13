import math

import numpy as np

from ml.model import MODEL_REGISTRY, forecast_sales


def _score_predictions(actual_values, predicted_values):
    errors = actual_values - predicted_values
    absolute_errors = np.abs(errors)
    mae = float(np.mean(absolute_errors))
    rmse = float(math.sqrt(np.mean(errors ** 2)))

    non_zero_mask = actual_values != 0
    if non_zero_mask.any():
        mape = float(np.mean(absolute_errors[non_zero_mask] / actual_values[non_zero_mask]) * 100)
    else:
        mape = None

    return {
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "mape": round(mape, 2) if mape is not None else None,
    }


def calculate_accuracy_metrics(dataframe):
    if dataframe.empty or len(dataframe) < 6:
        return {
            "model_name": None,
            "mae": None,
            "rmse": None,
            "mape": None,
            "message": "At least 6 sales rows are needed to compare forecasting models.",
            "model_scores": [],
        }

    test_size = max(2, min(7, round(len(dataframe) * 0.2)))
    train_df = dataframe.iloc[:-test_size].copy()
    test_df = dataframe.iloc[-test_size:].copy()

    if train_df.empty:
        return {
            "model_name": None,
            "mae": None,
            "rmse": None,
            "mape": None,
            "message": "Not enough training rows to calculate accuracy metrics.",
            "model_scores": [],
        }

    actual_values = test_df["sales"].to_numpy(dtype=float)
    model_scores = []

    for model_name in MODEL_REGISTRY:
        predictions = forecast_sales(train_df, test_size, model_name=model_name)
        predicted_values = np.array([item["predicted_sales"] for item in predictions], dtype=float)
        scores = _score_predictions(actual_values, predicted_values)
        model_scores.append({"model_name": model_name, **scores})

    def sort_key(score):
        mape = score["mape"] if score["mape"] is not None else float("inf")
        return (mape, score["rmse"], score["mae"])

    best_score = min(model_scores, key=sort_key)
    comparison = ", ".join(
        f"{score['model_name']}: MAPE {score['mape'] if score['mape'] is not None else 'N/A'}%"
        for score in model_scores
    )

    return {
        "model_name": best_score["model_name"],
        "mae": best_score["mae"],
        "rmse": best_score["rmse"],
        "mape": best_score["mape"],
        "message": (
            f"Auto-selected the best model using the last {test_size} historical rows "
            f"as a test set. Compared models: {comparison}."
        ),
        "model_scores": model_scores,
    }
