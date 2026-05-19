"""
test_fleet.py — Full test suite for Car Fleet Manager
Unit · Integration · API · Parametrized · BVA · Equivalence Partitioning
"""

import pytest
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from models import (
    Car, ElectricCar, Truck, Vehicle,
    ValidationException, VehicleNotFoundException, InvalidTransitionException,
)
from services import FleetManager, MaintenanceService


# ═══════════════════════════════════════════════════════════════════════════════
# UNIT TESTS — Validation
# ═══════════════════════════════════════════════════════════════════════════════

class TestYearValidation:
    @pytest.mark.unit
    @pytest.mark.smoke
    @pytest.mark.parametrize("year,should_pass", [
        (2020, True),
        (1985, False),
        (2030, False),
        (1990, True),
        (datetime.now().year, True),
        (datetime.now().year + 1, False),
    ])
    def test_year_validation(self, year, should_pass):
        if should_pass:
            c = Car(brand="BMW", model="M3", year=year, max_speed=200.0)
            assert c.year == year
        else:
            with pytest.raises(ValidationException):
                Car(brand="BMW", model="M3", year=year, max_speed=200.0)

    @pytest.mark.unit
    @pytest.mark.parametrize("year", [1989, datetime.now().year + 1])
    def test_year_bva_invalid(self, year):
        with pytest.raises(ValidationException):
            Car(brand="BMW", model="M3", year=year, max_speed=200.0)

    @pytest.mark.unit
    @pytest.mark.parametrize("year", [1990, 1991, datetime.now().year - 1, datetime.now().year])
    def test_year_bva_valid(self, year):
        c = Car(brand="BMW", model="M3", year=year, max_speed=200.0)
        assert c.year == year


class TestSpeedValidation:
    @pytest.mark.unit
    @pytest.mark.parametrize("speed,should_pass", [
        (-1, False),
        (0, False),
        (1, True),
        (299, True),
        (300, True),
        (301, True),
    ])
    def test_speed_bva(self, speed, should_pass):
        if should_pass:
            c = Car(brand="BMW", model="M3", year=2020, max_speed=speed)
            assert c.max_speed == float(speed)
        else:
            with pytest.raises(ValidationException):
                Car(brand="BMW", model="M3", year=2020, max_speed=speed)

    @pytest.mark.unit
    def test_speed_string_raises(self):
        with pytest.raises(ValidationException):
            Car(brand="BMW", model="M3", year=2020, max_speed="fast")

    @pytest.mark.unit
    def test_speed_negative_raises(self):
        with pytest.raises(ValidationException):
            Car(brand="BMW", model="M3", year=2020, max_speed=-50)


class TestFuelValidation:
    @pytest.mark.unit
    @pytest.mark.parametrize("fuel,should_pass", [
        (-1, False),
        (0, True),
        (1, True),
        (99, True),
        (100, True),
        (101, False),
    ])
    def test_fuel_bva(self, fuel, should_pass):
        if should_pass:
            c = Car(brand="BMW", model="M3", year=2020, max_speed=200.0, fuel_level=fuel)
            assert c.fuel_level == float(fuel)
        else:
            with pytest.raises(ValidationException):
                Car(brand="BMW", model="M3", year=2020, max_speed=200.0, fuel_level=fuel)


class TestBrandModelValidation:
    @pytest.mark.unit
    @pytest.mark.parametrize("brand,should_pass", [
        ("", False),
        ("A", False),        # 1 char
        ("BMW", True),       # valid
        ("Mercedes-Benz", True),
    ])
    def test_brand_equivalence_partitioning(self, brand, should_pass):
        if should_pass:
            c = Car(brand=brand, model="M3", year=2020, max_speed=200.0)
            assert c.brand == brand
        else:
            with pytest.raises(ValidationException):
                Car(brand=brand, model="M3", year=2020, max_speed=200.0)

    @pytest.mark.unit
    def test_brand_number_raises(self):
        with pytest.raises((ValidationException, AttributeError)):
            Car(brand=12345, model="M3", year=2020, max_speed=200.0)

    @pytest.mark.unit
    def test_model_empty_raises(self):
        with pytest.raises(ValidationException):
            Car(brand="BMW", model="", year=2020, max_speed=200.0)

    @pytest.mark.unit
    def test_model_one_char_raises(self):
        with pytest.raises(ValidationException):
            Car(brand="BMW", model="X", year=2020, max_speed=200.0)


# ═══════════════════════════════════════════════════════════════════════════════
# UNIT TESTS — Getters / Setters
# ═══════════════════════════════════════════════════════════════════════════════

class TestGettersSetters:
    @pytest.mark.unit
    def test_brand_setter_strips(self, sample_car):
        sample_car.brand = "  Porsche  "
        assert sample_car.brand == "Porsche"

    @pytest.mark.unit
    def test_fuel_setter_valid(self, sample_car):
        sample_car.fuel_level = 55.5
        assert sample_car.fuel_level == 55.5

    @pytest.mark.unit
    def test_fuel_setter_invalid(self, sample_car):
        with pytest.raises(ValidationException):
            sample_car.fuel_level = 150

    @pytest.mark.unit
    def test_speed_setter_invalid(self, sample_car):
        with pytest.raises(ValidationException):
            sample_car.max_speed = -10

    @pytest.mark.unit
    def test_id_is_readonly(self, sample_car):
        with pytest.raises(AttributeError):
            sample_car.id = "hacked"

    @pytest.mark.unit
    def test_year_setter_valid(self, sample_car):
        sample_car.year = 2019
        assert sample_car.year == 2019


# ═══════════════════════════════════════════════════════════════════════════════
# UNIT TESTS — Dunder methods
# ═══════════════════════════════════════════════════════════════════════════════

class TestDunderMethods:
    @pytest.mark.unit
    @pytest.mark.smoke
    def test_str_contains_brand(self, sample_car):
        s = str(sample_car)
        assert "BMW" in s
        assert "M3" in s

    @pytest.mark.unit
    def test_repr(self, sample_car):
        r = repr(sample_car)
        assert "Car(" in r
        assert "brand=" in r

    @pytest.mark.unit
    def test_eq_same_id(self, sample_car):
        assert sample_car == sample_car

    @pytest.mark.unit
    def test_eq_different_objects(self, sample_car):
        other = Car(brand="Audi", model="A3", year=2021, max_speed=220.0)
        assert sample_car != other

    @pytest.mark.unit
    def test_eq_non_vehicle(self, sample_car):
        assert not (sample_car == "not a vehicle")


# ═══════════════════════════════════════════════════════════════════════════════
# UNIT TESTS — Car, ElectricCar, Truck
# ═══════════════════════════════════════════════════════════════════════════════

class TestCar:
    @pytest.mark.unit
    def test_vehicle_type(self, sample_car):
        assert sample_car.vehicle_type() == "Car"

    @pytest.mark.unit
    def test_num_doors_valid(self):
        c = Car(brand="BMW", model="M3", year=2021, max_speed=290.0, num_doors=2)
        assert c.num_doors == 2

    @pytest.mark.unit
    def test_num_doors_invalid(self):
        with pytest.raises(ValidationException):
            Car(brand="BMW", model="M3", year=2021, max_speed=290.0, num_doors=7)

    @pytest.mark.unit
    def test_to_dict_has_num_doors(self, sample_car):
        d = sample_car.to_dict()
        assert "num_doors" in d

    @pytest.mark.unit
    def test_from_dict(self):
        c = Car.from_dict({"brand": "BMW", "model": "M3", "year": 2021, "max_speed": 290.0})
        assert c.brand == "BMW"


class TestElectricCar:
    @pytest.mark.unit
    def test_vehicle_type(self, sample_electric):
        assert sample_electric.vehicle_type() == "ElectricCar"

    @pytest.mark.unit
    def test_battery_capacity_positive(self, sample_electric):
        assert sample_electric.battery_capacity_kwh > 0

    @pytest.mark.unit
    def test_battery_invalid(self):
        with pytest.raises(ValidationException):
            ElectricCar(brand="Tesla", model="Model S", year=2022, max_speed=250.0,
                        battery_capacity_kwh=-10)

    @pytest.mark.unit
    def test_range_km(self, sample_electric):
        assert sample_electric.range_km == 630.0

    @pytest.mark.unit
    def test_describe_mentions_battery(self, sample_electric):
        assert "kWh" in sample_electric.describe()


class TestTruck:
    @pytest.mark.unit
    def test_vehicle_type(self, sample_truck):
        assert sample_truck.vehicle_type() == "Truck"

    @pytest.mark.unit
    def test_payload_valid(self, sample_truck):
        assert sample_truck.payload_tons == 25.0

    @pytest.mark.unit
    def test_payload_invalid(self):
        with pytest.raises(ValidationException):
            Truck(brand="Volvo", model="FH16", year=2020, max_speed=140.0, payload_tons=-5)

    @pytest.mark.unit
    def test_num_axles_minimum(self):
        with pytest.raises(ValidationException):
            Truck(brand="Volvo", model="FH16", year=2020, max_speed=140.0, num_axles=1)

    @pytest.mark.unit
    def test_to_dict_has_truck_fields(self, sample_truck):
        d = sample_truck.to_dict()
        assert "payload_tons" in d
        assert "num_axles" in d


# ═══════════════════════════════════════════════════════════════════════════════
# UNIT TESTS — State Machine
# ═══════════════════════════════════════════════════════════════════════════════

class TestStateMachine:
    @pytest.mark.unit
    @pytest.mark.smoke
    def test_available_to_in_use(self, sample_car):
        assert sample_car.status == "available"
        sample_car.transition_to("in_use")
        assert sample_car.status == "in_use"

    @pytest.mark.unit
    def test_available_to_maintenance(self, sample_car):
        sample_car.transition_to("maintenance")
        assert sample_car.status == "maintenance"

    @pytest.mark.unit
    def test_in_use_to_maintenance(self, sample_car):
        sample_car.transition_to("in_use")
        sample_car.transition_to("maintenance")
        assert sample_car.status == "maintenance"

    @pytest.mark.unit
    def test_in_use_to_available(self, sample_car):
        sample_car.transition_to("in_use")
        sample_car.transition_to("available")
        assert sample_car.status == "available"

    @pytest.mark.unit
    def test_maintenance_to_available(self, sample_car):
        sample_car.transition_to("maintenance")
        sample_car.transition_to("available")
        assert sample_car.status == "available"

    @pytest.mark.unit
    def test_invalid_transition_maintenance_to_in_use(self, sample_car):
        sample_car.transition_to("maintenance")
        with pytest.raises(InvalidTransitionException):
            sample_car.transition_to("in_use")

    @pytest.mark.unit
    def test_invalid_transition_available_to_available(self, sample_car):
        with pytest.raises(InvalidTransitionException):
            sample_car.transition_to("available")

    @pytest.mark.unit
    def test_invalid_transition_unknown_state(self, sample_car):
        with pytest.raises(InvalidTransitionException):
            sample_car.transition_to("destroyed")

    @pytest.mark.unit
    def test_status_preserved_after_failed_transition(self, sample_car):
        sample_car.transition_to("maintenance")
        try:
            sample_car.transition_to("in_use")
        except InvalidTransitionException:
            pass
        assert sample_car.status == "maintenance"

    @pytest.mark.unit
    def test_status_history_records_transition(self, sample_car):
        sample_car.transition_to("in_use")
        assert len(sample_car.status_history) == 1
        assert sample_car.status_history[0]["from"] == "available"
        assert sample_car.status_history[0]["to"] == "in_use"


# ═══════════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS — FleetManager
# ═══════════════════════════════════════════════════════════════════════════════

class TestFleetManager:
    @pytest.mark.integration
    @pytest.mark.smoke
    def test_add_vehicle_appears_in_list(self, fleet_manager):
        fleet_manager.add_vehicle({"type": "Car", "brand": "BMW", "model": "M3", "year": 2021, "max_speed": 290.0})
        assert fleet_manager.count() == 1

    @pytest.mark.integration
    def test_get_vehicle_valid_id(self, fleet_manager, sample_car):
        fleet_manager.add_vehicle_obj(sample_car)
        fetched = fleet_manager.get_vehicle(sample_car.id)
        assert fetched == sample_car

    @pytest.mark.integration
    def test_get_vehicle_invalid_id_raises(self, fleet_manager):
        with pytest.raises(VehicleNotFoundException):
            fleet_manager.get_vehicle("nonexistent-id")

    @pytest.mark.integration
    def test_update_vehicle_brand(self, fleet_manager, sample_car):
        fleet_manager.add_vehicle_obj(sample_car)
        fleet_manager.update_vehicle(sample_car.id, {"brand": "Porsche"})
        assert fleet_manager.get_vehicle(sample_car.id).brand == "Porsche"

    @pytest.mark.integration
    def test_update_invalid_field_raises(self, fleet_manager, sample_car):
        fleet_manager.add_vehicle_obj(sample_car)
        with pytest.raises(ValidationException):
            fleet_manager.update_vehicle(sample_car.id, {"year": 1800})

    @pytest.mark.integration
    def test_delete_vehicle(self, fleet_manager, sample_car):
        fleet_manager.add_vehicle_obj(sample_car)
        fleet_manager.delete_vehicle(sample_car.id)
        assert fleet_manager.count() == 0

    @pytest.mark.integration
    def test_delete_nonexistent_raises(self, fleet_manager):
        with pytest.raises(VehicleNotFoundException):
            fleet_manager.delete_vehicle("bad-id")

    @pytest.mark.integration
    def test_list_all_vehicles(self, populated_fleet):
        all_v = populated_fleet.list_vehicles()
        assert len(all_v) == 3

    @pytest.mark.integration
    def test_filter_by_status(self, populated_fleet):
        # All vehicles start as 'available'
        available = populated_fleet.list_vehicles(status="available")
        assert len(available) == 3

    @pytest.mark.integration
    def test_filter_by_brand(self, populated_fleet):
        result = populated_fleet.list_vehicles(brand="Audi")
        assert len(result) == 1
        assert result[0].brand == "Audi"

    @pytest.mark.integration
    def test_filter_brand_case_insensitive(self, populated_fleet):
        result = populated_fleet.list_vehicles(brand="audi")
        assert len(result) == 1

    @pytest.mark.integration
    def test_manages_multiple_vehicle_types(self, populated_fleet):
        types = {v.vehicle_type() for v in populated_fleet.list_vehicles()}
        assert "Car" in types
        assert "ElectricCar" in types
        assert "Truck" in types

    @pytest.mark.integration
    def test_change_status_via_fleet_manager(self, fleet_manager, sample_car):
        fleet_manager.add_vehicle_obj(sample_car)
        fleet_manager.change_status(sample_car.id, "in_use")
        assert fleet_manager.get_vehicle(sample_car.id).status == "in_use"

    @pytest.mark.integration
    def test_generate_report(self, populated_fleet):
        report = populated_fleet.generate_report()
        assert report["total_vehicles"] == 3
        assert "by_status" in report
        assert "by_type" in report

    @pytest.mark.integration
    def test_count_by_status(self, populated_fleet):
        counts = populated_fleet.count_by_status()
        assert counts["available"] == 3


# ═══════════════════════════════════════════════════════════════════════════════
# UNIT TESTS — MaintenanceService
# ═══════════════════════════════════════════════════════════════════════════════

class TestMaintenanceService:
    @pytest.mark.unit
    def test_schedule_maintenance(self, sample_car):
        svc = MaintenanceService()
        record = svc.schedule_maintenance(sample_car, notes="Oil change")
        assert record["vehicle_id"] == sample_car.id
        assert record["notes"] == "Oil change"

    @pytest.mark.unit
    def test_get_maintenance_history(self, sample_car):
        svc = MaintenanceService()
        svc.schedule_maintenance(sample_car)
        svc.schedule_maintenance(sample_car)
        history = svc.get_maintenance_history(sample_car.id)
        assert len(history) == 2

    @pytest.mark.unit
    def test_estimate_cost_increases_with_age(self):
        old_car = Car(brand="Ford", model="Focus", year=1990, max_speed=180.0)
        new_car = Car(brand="BMW", model="M3", year=2023, max_speed=290.0)
        svc = MaintenanceService()
        assert svc.estimate_cost(old_car) > svc.estimate_cost(new_car)

    @pytest.mark.unit
    def test_empty_history_for_unknown_vehicle(self):
        svc = MaintenanceService()
        history = svc.get_maintenance_history("unknown-id")
        assert history == []


# ═══════════════════════════════════════════════════════════════════════════════
# API TESTS (require running Flask server on port 5000)
# ═══════════════════════════════════════════════════════════════════════════════

pytestmark_api = pytest.mark.api

VALID_CAR_PAYLOAD = {
    "type": "Car",
    "brand": "Mazda",
    "model": "MX-5",
    "year": 2021,
    "max_speed": 215.0,
    "fuel_level": 80.0,
    "num_doors": 2,
}


@pytest.mark.api
class TestAPIVehicles:
    def test_post_vehicle_valid(self, api_client, api_base_url):
        r = api_client.post(f"{api_base_url}/vehicles", json=VALID_CAR_PAYLOAD)
        assert r.status_code == 201
        data = r.json()
        assert data["brand"] == "Mazda"
        assert "id" in data

    def test_post_vehicle_invalid_year(self, api_client, api_base_url):
        payload = {**VALID_CAR_PAYLOAD, "year": 1850}
        r = api_client.post(f"{api_base_url}/vehicles", json=payload)
        assert r.status_code == 400
        assert "error" in r.json()

    def test_post_vehicle_invalid_brand(self, api_client, api_base_url):
        payload = {**VALID_CAR_PAYLOAD, "brand": ""}
        r = api_client.post(f"{api_base_url}/vehicles", json=payload)
        assert r.status_code == 400

    def test_get_all_vehicles(self, api_client, api_base_url):
        r = api_client.get(f"{api_base_url}/vehicles")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_get_vehicle_by_valid_id(self, api_client, api_base_url):
        # First create one
        created = api_client.post(f"{api_base_url}/vehicles", json=VALID_CAR_PAYLOAD).json()
        vid = created["id"]
        r = api_client.get(f"{api_base_url}/vehicles/{vid}")
        assert r.status_code == 200
        assert r.json()["id"] == vid

    def test_get_vehicle_by_invalid_id(self, api_client, api_base_url):
        r = api_client.get(f"{api_base_url}/vehicles/nonexistent-123")
        assert r.status_code == 404

    def test_put_update_vehicle(self, api_client, api_base_url):
        created = api_client.post(f"{api_base_url}/vehicles", json=VALID_CAR_PAYLOAD).json()
        vid = created["id"]
        r = api_client.put(f"{api_base_url}/vehicles/{vid}", json={"fuel_level": 50.0})
        assert r.status_code == 200
        assert r.json()["fuel_level"] == 50.0

    def test_delete_vehicle(self, api_client, api_base_url):
        created = api_client.post(f"{api_base_url}/vehicles", json=VALID_CAR_PAYLOAD).json()
        vid = created["id"]
        r = api_client.delete(f"{api_base_url}/vehicles/{vid}")
        assert r.status_code == 204
        # Verify it's gone
        r2 = api_client.get(f"{api_base_url}/vehicles/{vid}")
        assert r2.status_code == 404

    @pytest.mark.smoke
    def test_change_status_valid(self, api_client, api_base_url):
        created = api_client.post(f"{api_base_url}/vehicles", json=VALID_CAR_PAYLOAD).json()
        vid = created["id"]
        r = api_client.post(f"{api_base_url}/vehicles/{vid}/status", json={"status": "in_use"})
        assert r.status_code == 200
        assert r.json()["status"] == "in_use"

    def test_change_status_invalid_transition(self, api_client, api_base_url):
        created = api_client.post(f"{api_base_url}/vehicles", json=VALID_CAR_PAYLOAD).json()
        vid = created["id"]
        # available → available is invalid
        r = api_client.post(f"{api_base_url}/vehicles/{vid}/status", json={"status": "available"})
        assert r.status_code == 400

    def test_filter_by_status(self, api_client, api_base_url):
        r = api_client.get(f"{api_base_url}/vehicles", params={"status": "available"})
        assert r.status_code == 200
        data = r.json()
        assert all(v["status"] == "available" for v in data)

    def test_filter_by_brand(self, api_client, api_base_url):
        api_client.post(f"{api_base_url}/vehicles", json=VALID_CAR_PAYLOAD)
        r = api_client.get(f"{api_base_url}/vehicles", params={"brand": "Mazda"})
        assert r.status_code == 200
        data = r.json()
        assert all(v["brand"] == "Mazda" for v in data)

    def test_get_report(self, api_client, api_base_url):
        r = api_client.get(f"{api_base_url}/vehicles/report")
        assert r.status_code == 200
        data = r.json()
        assert "total_vehicles" in data
        assert "by_status" in data

    def test_post_missing_body(self, api_client, api_base_url):
        r = api_client.post(f"{api_base_url}/vehicles", data="not json",
                            headers={"Content-Type": "text/plain"})
        assert r.status_code == 400
