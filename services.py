"""
Car Fleet Manager - Services
FleetManager (composition) and MaintenanceService (single responsibility)
"""

from datetime import datetime
from models import (
    Vehicle, Car, ElectricCar, Truck,
    vehicle_from_dict, VEHICLE_TYPE_MAP,
    VehicleNotFoundException, ValidationException, InvalidTransitionException,
    Reportable,
)


# ─── MaintenanceService ────────────────────────────────────────────────────────

class MaintenanceService:
    """
    Single Responsibility: handles maintenance scheduling and records.
    Does NOT manage vehicle CRUD — that's FleetManager's job.
    """

    def __init__(self):
        self._maintenance_log: dict[str, list] = {}  # vehicle_id → list of records

    def schedule_maintenance(self, vehicle: Vehicle, notes: str = "") -> dict:
        """Record a maintenance event for a vehicle."""
        record = {
            "vehicle_id": vehicle.id,
            "vehicle": f"{vehicle.brand} {vehicle.model}",
            "timestamp": datetime.utcnow().isoformat(),
            "notes": notes,
            "status_at_time": vehicle.status,
        }
        self._maintenance_log.setdefault(vehicle.id, []).append(record)
        return record

    def get_maintenance_history(self, vehicle_id: str) -> list:
        return self._maintenance_log.get(vehicle_id, [])

    def get_all_maintenance_records(self) -> list:
        all_records = []
        for records in self._maintenance_log.values():
            all_records.extend(records)
        return sorted(all_records, key=lambda r: r["timestamp"], reverse=True)

    @staticmethod
    def estimate_cost(vehicle: Vehicle) -> float:
        """Static: cost estimate based on vehicle age."""
        age = datetime.now().year - vehicle.year
        base = 200.0
        return round(base + age * 50.0, 2)

    @classmethod
    def from_fleet(cls, fleet_manager: "FleetManager") -> "MaintenanceService":
        """Classmethod factory: create a MaintenanceService seeded from a fleet."""
        svc = cls()
        for vehicle in fleet_manager.list_vehicles():
            if vehicle.status == "maintenance":
                svc.schedule_maintenance(vehicle, notes="Auto-logged on service creation.")
        return svc


# ─── FleetManager ──────────────────────────────────────────────────────────────

class FleetManager(Reportable):
    """
    Manages a fleet of Vehicle objects via COMPOSITION (HAS-A).
    Full CRUD: add, get, update, delete, list.
    """

    def __init__(self):
        self._vehicles: dict[str, Vehicle] = {}  # id → Vehicle

    # ── Create ─────────────────────────────────────────────────────────────────
    def add_vehicle(self, data: dict) -> Vehicle:
        """Create and add a vehicle from a dict payload."""
        vehicle = vehicle_from_dict(data)
        self._vehicles[vehicle.id] = vehicle
        return vehicle

    def add_vehicle_obj(self, vehicle: Vehicle) -> Vehicle:
        """Add a pre-built Vehicle instance."""
        self._vehicles[vehicle.id] = vehicle
        return vehicle

    # ── Read ───────────────────────────────────────────────────────────────────
    def get_vehicle(self, vehicle_id: str) -> Vehicle:
        vehicle = self._vehicles.get(vehicle_id)
        if vehicle is None:
            raise VehicleNotFoundException(f"Vehicle with id '{vehicle_id}' not found.")
        return vehicle

    def list_vehicles(self, status: str = None, brand: str = None) -> list[Vehicle]:
        vehicles = list(self._vehicles.values())
        if status:
            vehicles = [v for v in vehicles if v.status == status]
        if brand:
            vehicles = [v for v in vehicles if v.brand.lower() == brand.lower()]
        return vehicles

    # ── Update ─────────────────────────────────────────────────────────────────
    def update_vehicle(self, vehicle_id: str, data: dict) -> Vehicle:
        """Update mutable fields on an existing vehicle."""
        vehicle = self.get_vehicle(vehicle_id)
        updatable = {
            "brand": "brand",
            "model": "model",
            "year": "year",
            "max_speed": "max_speed",
            "fuel_level": "fuel_level",
        }
        for key, attr in updatable.items():
            if key in data:
                setattr(vehicle, attr, data[key])

        # Subclass-specific fields
        if isinstance(vehicle, Car) and "num_doors" in data:
            vehicle.num_doors = data["num_doors"]
        if isinstance(vehicle, ElectricCar):
            if "battery_capacity_kwh" in data:
                vehicle.battery_capacity_kwh = data["battery_capacity_kwh"]
            if "range_km" in data:
                vehicle.range_km = data["range_km"]
        if isinstance(vehicle, Truck):
            if "payload_tons" in data:
                vehicle.payload_tons = data["payload_tons"]
            if "num_axles" in data:
                vehicle.num_axles = data["num_axles"]

        return vehicle

    # ── Delete ─────────────────────────────────────────────────────────────────
    def delete_vehicle(self, vehicle_id: str) -> bool:
        if vehicle_id not in self._vehicles:
            raise VehicleNotFoundException(f"Vehicle with id '{vehicle_id}' not found.")
        del self._vehicles[vehicle_id]
        return True

    # ── Status transition ──────────────────────────────────────────────────────
    def change_status(self, vehicle_id: str, new_status: str) -> Vehicle:
        vehicle = self.get_vehicle(vehicle_id)
        vehicle.transition_to(new_status)
        return vehicle

    # ── Stats ──────────────────────────────────────────────────────────────────
    def count(self) -> int:
        return len(self._vehicles)

    def count_by_status(self) -> dict:
        result = {"available": 0, "in_use": 0, "maintenance": 0}
        for v in self._vehicles.values():
            result[v.status] = result.get(v.status, 0) + 1
        return result

    def count_by_type(self) -> dict:
        result = {}
        for v in self._vehicles.values():
            t = v.vehicle_type()
            result[t] = result.get(t, 0) + 1
        return result

    # ── Reportable interface ───────────────────────────────────────────────────
    def generate_report(self) -> dict:
        vehicles = list(self._vehicles.values())
        return {
            "generated_at": datetime.utcnow().isoformat(),
            "total_vehicles": len(vehicles),
            "by_status": self.count_by_status(),
            "by_type": self.count_by_type(),
            "average_fuel_level": (
                round(sum(v.fuel_level for v in vehicles) / len(vehicles), 2)
                if vehicles else 0
            ),
            "vehicles": [v.generate_report() for v in vehicles],
        }

    @staticmethod
    def supported_types() -> list:
        return list(VEHICLE_TYPE_MAP.keys())
