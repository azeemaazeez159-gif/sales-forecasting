from flask import Flask, redirect, render_template, url_for

from config import Config
from database.db_connection import initialize_database
from routes.dashboard_routes import dashboard_bp
from routes.forecast_routes import forecast_bp
from routes.upload_routes import upload_bp
from utils.helpers import ensure_directories

app = Flask(__name__)
app.config.from_object(Config)

@app.route('/')
def home():
    return render_template("index.html")


@app.route('/init-db')
def init_db():
    initialize_database()
    return redirect(url_for("dashboard.dashboard_home"))

app.register_blueprint(upload_bp, url_prefix='/upload')
app.register_blueprint(forecast_bp, url_prefix='/forecast')
app.register_blueprint(dashboard_bp, url_prefix='/dashboard')

if __name__ == '__main__':
    ensure_directories(Config.RAW_DATA_DIR, Config.PROCESSED_DATA_DIR)
    app.run(debug=True)
