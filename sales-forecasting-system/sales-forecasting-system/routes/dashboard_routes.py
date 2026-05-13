from flask import Blueprint, redirect, render_template, url_for

from database.models import delete_dataset, get_dashboard_summary, get_datasets


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def dashboard_home():
    datasets = get_datasets()
    summary = get_dashboard_summary()
    return render_template("dashboard.html", datasets=datasets, summary=summary)


@dashboard_bp.route("/dataset/<int:dataset_id>/delete", methods=["POST"])
def delete_uploaded_dataset(dataset_id):
    delete_dataset(dataset_id)
    return redirect(url_for("dashboard.dashboard_home"))
