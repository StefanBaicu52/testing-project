"""
conftest.py — Shared pytest fixtures for Car Fleet Manager tests
"""

import pytest
import sys
import os

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(__file__))

from models import Car, ElectricCar, Truck
from services import FleetManager


# ─── Unit / Integration Fixtures ──────────────────────────────────────────────

@pytest.fixture
def sample_car():
    """A valid Car instance."""
    return Car(brand="BMW", model="M3", year=2021, max_speed=290.0, fuel_level=80.0, num_doors=4)


@pytest.fixture
def sample_electric():
    """A valid ElectricCar instance."""
    return ElectricCar(
        brand="Tesla", model="Model S", year=2022, max_speed=322.0,
        fuel_level=95.0, battery_capacity_kwh=100.0, range_km=630.0
    )


@pytest.fixture
def sample_truck():
    """A valid Truck instance."""
    return Truck(
        brand="Volvo", model="FH16", year=2020, max_speed=140.0,
        fuel_level=60.0, payload_tons=25.0, num_axles=3
    )


@pytest.fixture
def fleet_manager():
    """Empty FleetManager."""
    return FleetManager()


@pytest.fixture
def populated_fleet():
    """FleetManager pre-loaded with 3 vehicles."""
    fm = FleetManager()
    fm.add_vehicle_obj(Car(brand="Audi", model="A4", year=2020, max_speed=240.0, fuel_level=75.0))
    fm.add_vehicle_obj(ElectricCar(brand="Rivian", model="R1T", year=2022, max_speed=200.0,
                                   fuel_level=88.0, battery_capacity_kwh=135.0, range_km=500.0))
    fm.add_vehicle_obj(Truck(brand="MAN", model="TGX", year=2019, max_speed=120.0,
                             fuel_level=50.0, payload_tons=20.0, num_axles=2))
    return fm


# ─── API Fixtures ─────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def api_base_url():
    return "http://localhost:5000"


@pytest.fixture
def api_client(api_base_url):
    """requests session pointed at the running Flask app."""
    import requests
    session = requests.Session()
    session.base_url = api_base_url
    return session
