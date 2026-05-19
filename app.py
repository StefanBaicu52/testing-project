"""
Car Fleet Manager - Flask Application
REST API + Web UI (Jinja2 templates) + Session-based auth
"""

from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash
from functools import wraps

from models import (
    Car, ElectricCar, Truck,
    VehicleNotFoundException, InvalidTransitionException, ValidationException,
)
from services import FleetManager, MaintenanceService

app = Flask(__name__)
app.secret_key = "fleet_secret_key_2024_xK9mP"

# ─── Global Instances ──────────────────────────────────────────────────────────
fleet = FleetManager()
maintenance_svc = MaintenanceService()

# ─── Hardcoded credentials ─────────────────────────────────────────────────────
USERS = {
    "admin": "porsche123",
    "tester": "test123",
}

# ─── Seed Data ─────────────────────────────────────────────────────────────────
def seed_data():
    vehicles = [
        Car(brand="BMW", model="M3 Competition", year=2022, max_speed=290, fuel_level=85.0, num_doors=4),
        Car(brand="Porsche", model="911 Carrera S", year=2023, max_speed=308, fuel_level=60.0, num_doors=2),
        ElectricCar(brand="Tesla", model="Model S Plaid", year=2023, max_speed=322, fuel_level=92.0,
                    battery_capacity_kwh=100.0, range_km=628.0),
        ElectricCar(brand="Lucid", model="Air Grand Touring", year=2022, max_speed=270, fuel_level=45.0,
                    battery_capacity_kwh=118.0, range_km=837.0),
        Truck(brand="Volvo", model="FH16 750", year=2021, max_speed=140, fuel_level=70.0,
              payload_tons=25.0, num_axles=3),
        Truck(brand="Mercedes-Benz", model="Actros 1863", year=2020, max_speed=130, fuel_level=55.0,
              payload_tons=18.0, num_axles=2),
        Car(brand="Audi", model="RS6 Avant", year=2022, max_speed=280, fuel_level=78.0, num_doors=5),
    ]

    for v in vehicles:
        fleet.add_vehicle_obj(v)

    # Set some non-default statuses for variety
    vehicle_list = fleet.list_vehicles()
    vehicle_list[1].transition_to("in_use")
    vehicle_list[2].transition_to("maintenance")
    vehicle_list[4].transition_to("in_use")


seed_data()

# ─── Auth helpers ──────────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ═══════════════════════════════════════════════════════════════════════════════
# WEB ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            error = "Both username and password are required."
        elif USERS.get(username) != password:
            error = "Invalid username or password."
        else:
            session["username"] = username
            return redirect(url_for("dashboard"))
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    status_filter = request.args.get("status", "")
    brand_filter = request.args.get("brand", "")
    vehicles = fleet.list_vehicles(
        status=status_filter or None,
        brand=brand_filter or None,
    )
    return render_template(
        "dashboard.html",
        vehicles=vehicles,
        username=session.get("username"),
        status_filter=status_filter,
        brand_filter=brand_filter,
        all_statuses=["available", "in_use", "maintenance"],
    )


@app.route("/vehicles/<vehicle_id>/detail")
@login_required
def vehicle_detail(vehicle_id):
    try:
        vehicle = fleet.get_vehicle(vehicle_id)
    except VehicleNotFoundException:
        flash("Vehicle not found.", "error")
        return redirect(url_for("dashboard"))
    return render_template("vehicle_detail.html", vehicle=vehicle, username=session.get("username"))


# ═══════════════════════════════════════════════════════════════════════════════
# REST API ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

def error_response(message: str, code: int):
    return jsonify({"error": message}), code


# ── POST /vehicles ─────────────────────────────────────────────────────────────
@app.route("/vehicles", methods=["POST"])
def create_vehicle():
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be valid JSON.", 400)
    try:
        vehicle = fleet.add_vehicle(data)
        return jsonify(vehicle.to_dict()), 201
    except ValidationException as e:
        return error_response(str(e), 400)
    except Exception as e:
        return error_response(f"Unexpected error: {e}", 500)


# ── GET /vehicles ──────────────────────────────────────────────────────────────
@app.route("/vehicles", methods=["GET"])
def list_vehicles():
    status = request.args.get("status")
    brand = request.args.get("brand")
    try:
        vehicles = fleet.list_vehicles(status=status, brand=brand)
        return jsonify([v.to_dict() for v in vehicles]), 200
    except Exception as e:
        return error_response(str(e), 500)


# ── GET /vehicles/report ───────────────────────────────────────────────────────
@app.route("/vehicles/report", methods=["GET"])
def fleet_report():
    return jsonify(fleet.generate_report()), 200


# ── GET /vehicles/<id> ─────────────────────────────────────────────────────────
@app.route("/vehicles/<vehicle_id>", methods=["GET"])
def get_vehicle(vehicle_id):
    try:
        vehicle = fleet.get_vehicle(vehicle_id)
        return jsonify(vehicle.to_dict()), 200
    except VehicleNotFoundException as e:
        return error_response(str(e), 404)


# ── PUT /vehicles/<id> ─────────────────────────────────────────────────────────
@app.route("/vehicles/<vehicle_id>", methods=["PUT"])
def update_vehicle(vehicle_id):
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be valid JSON.", 400)
    try:
        vehicle = fleet.update_vehicle(vehicle_id, data)
        return jsonify(vehicle.to_dict()), 200
    except VehicleNotFoundException as e:
        return error_response(str(e), 404)
    except ValidationException as e:
        return error_response(str(e), 400)
    except Exception as e:
        return error_response(f"Unexpected error: {e}", 500)


# ── DELETE /vehicles/<id> ──────────────────────────────────────────────────────
@app.route("/vehicles/<vehicle_id>", methods=["DELETE"])
def delete_vehicle(vehicle_id):
    try:
        fleet.delete_vehicle(vehicle_id)
        return "", 204
    except VehicleNotFoundException as e:
        return error_response(str(e), 404)


# ── POST /vehicles/<id>/status ─────────────────────────────────────────────────
@app.route("/vehicles/<vehicle_id>/status", methods=["POST"])
def change_status(vehicle_id):
    data = request.get_json(silent=True)
    if not data or "status" not in data:
        return error_response("JSON body with 'status' field is required.", 400)
    try:
        vehicle = fleet.change_status(vehicle_id, data["status"])
        return jsonify(vehicle.to_dict()), 200
    except VehicleNotFoundException as e:
        return error_response(str(e), 404)
    except InvalidTransitionException as e:
        return error_response(str(e), 400)
    except Exception as e:
        return error_response(str(e), 400)


# ── Dashboard API helpers (used by JS) ─────────────────────────────────────────
@app.route("/api/vehicles/<vehicle_id>/status", methods=["POST"])
def api_change_status(vehicle_id):
    data = request.get_json(silent=True)
    if not data or "status" not in data:
        return error_response("JSON body with 'status' field is required.", 400)
    try:
        vehicle = fleet.change_status(vehicle_id, data["status"])
        return jsonify(vehicle.to_dict()), 200
    except VehicleNotFoundException as e:
        return error_response(str(e), 404)
    except InvalidTransitionException as e:
        return error_response(str(e), 400)
    except Exception as e:
        return error_response(str(e), 400)


@app.route("/api/vehicles", methods=["POST"])
def api_create_vehicle():
    data = request.get_json(silent=True)
    if not data:
        return error_response("Request body must be valid JSON.", 400)
    try:
        vehicle = fleet.add_vehicle(data)
        return jsonify(vehicle.to_dict()), 201
    except ValidationException as e:
        return error_response(str(e), 400)


@app.route("/api/vehicles/<vehicle_id>", methods=["DELETE"])
def api_delete_vehicle(vehicle_id):
    try:
        fleet.delete_vehicle(vehicle_id)
        return jsonify({"deleted": True}), 200
    except VehicleNotFoundException as e:
        return error_response(str(e), 404)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
