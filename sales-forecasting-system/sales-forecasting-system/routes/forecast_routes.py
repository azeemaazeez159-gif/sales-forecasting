import csv
from decimal import Decimal
from io import StringIO

from flask import Blueprint, Response, jsonify, redirect, render_template, request, url_for

from database.models import get_dataset, get_model_metrics, get_predictions, get_sales_data
from ml.feature_engineering import sales_rows_to_dataframe
from ml.predict import generate_and_store_predictions
from utils.validators import validate_forecast_days


forecast_bp = Blueprint("forecast", __name__)


def _as_float(value):
    if isinstance(value, Decimal):
        return float(value)
    return float(value or 0)


def build_business_insights(predictions, recent_sales):
    if not predictions:
        return None

    forecast_values = [_as_float(row["predicted_sales"]) for row in predictions]
    total_forecast = round(sum(forecast_values), 2)
    average_forecast = round(total_forecast / len(forecast_values), 2)

    highest_index = max(range(len(predictions)), key=lambda index: forecast_values[index])
    lowest_index = min(range(len(predictions)), key=lambda index: forecast_values[index])
    first_value = forecast_values[0]
    last_value = forecast_values[-1]
    trend_change = last_value - first_value
    trend_percent = round((trend_change / first_value) * 100, 2) if first_value else 0

    if trend_percent > 3:
        trend_label = "Increasing"
        trend_message = "Sales are expected to grow. Consider increasing hiring to meet demand and expand strategic planning to capture market share."
    elif trend_percent < -3:
        trend_label = "Decreasing"
        trend_message = "Sales are expected to decline. Focus strategic planning on retention, pause non-essential hiring, and optimize current budget."
    else:
        trend_label = "Stable"
        trend_message = "Sales are expected to remain steady. Maintain current hiring levels and focus strategic planning on steady incremental growth."

    recent_average = None
    if recent_sales:
        recent_average = round(
            sum(_as_float(row["sales"]) for row in recent_sales) / len(recent_sales),
            2,
        )

    inventory_buffer = round(average_forecast * 1.15, 2)
    budget_baseline = round(total_forecast * 0.7, 2)

    return {
        "forecast_days": len(predictions),
        "total_forecast": total_forecast,
        "average_forecast": average_forecast,
        "highest_date": predictions[highest_index]["prediction_date"],
        "highest_value": round(forecast_values[highest_index], 2),
        "lowest_date": predictions[lowest_index]["prediction_date"],
        "lowest_value": round(forecast_values[lowest_index], 2),
        "trend_label": trend_label,
        "trend_percent": abs(trend_percent),
        "trend_message": trend_message,
        "recent_average": recent_average,
        "inventory_buffer": inventory_buffer,
        "budget_baseline": budget_baseline,
    }


@forecast_bp.route("/<int:dataset_id>", methods=["GET", "POST"])
def forecast_dataset(dataset_id):
    dataset = get_dataset(dataset_id)
    if not dataset:
        return render_template("result.html", error="Dataset not found")

    if request.method == "POST":
        try:
            period = request.form.get("period")
            days_value = period if period and period != "custom" else request.form.get("days", 30)
            days = validate_forecast_days(days_value)
            generate_and_store_predictions(dataset_id, days)
        except Exception as exc:
            return render_template("result.html", dataset=dataset, error=str(exc))

        return redirect(url_for("forecast.forecast_dataset", dataset_id=dataset_id))

    sales_rows = get_sales_data(dataset_id)
    sales_df = sales_rows_to_dataframe(sales_rows)
    predictions = get_predictions(dataset_id)
    metrics = get_model_metrics(dataset_id)

    recent_sales = []
    if not sales_df.empty:
        recent_sales = sales_df.tail(10).to_dict("records")

    business_insights = build_business_insights(predictions, recent_sales)

    return render_template(
        "result.html",
        dataset=dataset,
        recent_sales=recent_sales,
        predictions=predictions,
        metrics=metrics,
        business_insights=business_insights,
    )


@forecast_bp.route("/<int:dataset_id>/chart-data")
def forecast_chart_data(dataset_id):
    dataset = get_dataset(dataset_id)
    if not dataset:
        return jsonify({"error": "Dataset not found"}), 404

    sales_rows = get_sales_data(dataset_id)
    predictions = get_predictions(dataset_id)
    metrics = get_model_metrics(dataset_id)

    actual = [
        {
            "date": row["sale_date"].isoformat(),
            "sales": float(row["sales"]),
        }
        for row in sales_rows
    ]
    predicted = [
        {
            "date": row["prediction_date"].isoformat(),
            "sales": float(row["predicted_sales"]),
        }
        for row in predictions
    ]

    return jsonify(
        {
            "dataset": {
                "id": dataset["id"],
                "filename": dataset["original_filename"],
                "row_count": dataset["row_count"],
            },
            "actual": actual,
            "predicted": predicted,
            "metrics": {
                "mae": float(metrics["mae"]) if metrics and metrics["mae"] is not None else None,
                "rmse": float(metrics["rmse"]) if metrics and metrics["rmse"] is not None else None,
                "mape": float(metrics["mape"]) if metrics and metrics["mape"] is not None else None,
                "notes": metrics["notes"] if metrics else None,
            },
        }
    )


@forecast_bp.route("/<int:dataset_id>/export")
def export_predictions(dataset_id):
    dataset = get_dataset(dataset_id)
    if not dataset:
        return render_template("result.html", error="Dataset not found")

    predictions = get_predictions(dataset_id)
    if not predictions:
        return render_template(
            "result.html",
            dataset=dataset,
            error="No predictions available. Generate a forecast before exporting.",
        )

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["prediction_date", "predicted_sales", "model_name"])

    for prediction in predictions:
        writer.writerow(
            [
                prediction["prediction_date"].isoformat(),
                prediction["predicted_sales"],
                prediction["model_name"],
            ]
        )

    filename = f"forecast_dataset_{dataset_id}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
