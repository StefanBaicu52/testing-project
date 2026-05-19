"""
Car Fleet Manager - Core Models
OOP Architecture with abstract classes, state machine, validation
"""

from abc import ABC, abstractmethod
from datetime import datetime
import uuid


# ─── Custom Exceptions ────────────────────────────────────────────────────────

class ValidationException(Exception):
    """Raised when input data fails validation."""
    pass


class VehicleNotFoundException(Exception):
    """Raised when a vehicle cannot be found by ID."""
    pass


class InvalidTransitionException(Exception):
    """Raised when an invalid state transition is attempted."""
    pass


# ─── State Machine ─────────────────────────────────────────────────────────────

VALID_TRANSITIONS = {
    "available": ["in_use", "maintenance"],
    "in_use": ["maintenance", "available"],
    "maintenance": ["available"],
}

VALID_STATES = list(VALID_TRANSITIONS.keys())


# ─── Reportable Interface ──────────────────────────────────────────────────────

class Reportable(ABC):
    @abstractmethod
    def generate_report(self) -> dict:
        """Generate a report dictionary for this entity."""
        pass


# ─── Abstract Base Vehicle ────────────────────────────────────────────────────

class Vehicle(Reportable):
    """
    Abstract base class for all vehicles.
    Uses private/protected attributes with @property getters/setters.
    """

    def __init__(self, brand: str, model: str, year: int, max_speed: float, fuel_level: float = 100.0):
        self._id = str(uuid.uuid4())
        self._status_history = []
        self._status = "available"
        self._created_at = datetime.utcnow().isoformat()

        # Use setters for validation
        self.brand = brand
        self.model = model
        self.year = year
        self.max_speed = max_speed
        self.fuel_level = fuel_level

    # ── ID (read-only) ─────────────────────────────────────────────────────────
    @property
    def id(self) -> str:
        return self._id

    # ── Brand ──────────────────────────────────────────────────────────────────
    @property
    def brand(self) -> str:
        return self._brand

    @brand.setter
    def brand(self, value: str):
        if not isinstance(value, str) or not value.strip():
            raise ValidationException("Brand must be a non-empty string.")
        if len(value.strip()) < 2:
            raise ValidationException("Brand must be at least 2 characters long.")
        self._brand = value.strip()

    # ── Model ──────────────────────────────────────────────────────────────────
    @property
    def model(self) -> str:
        return self._model

    @model.setter
    def model(self, value: str):
        if not isinstance(value, str) or not value.strip():
            raise ValidationException("Model must be a non-empty string.")
        if len(value.strip()) < 2:
            raise ValidationException("Model must be at least 2 characters long.")
        self._model = value.strip()

    # ── Year ───────────────────────────────────────────────────────────────────
    @property
    def year(self) -> int:
        return self._year

    @year.setter
    def year(self, value: int):
        current_year = datetime.now().year
        if not isinstance(value, int):
            raise ValidationException("Year must be an integer.")
        if value < 1990 or value > current_year:
            raise ValidationException(
                f"Year must be between 1990 and {current_year}, got {value}."
            )
        self._year = value

    # ── Max Speed ──────────────────────────────────────────────────────────────
    @property
    def max_speed(self) -> float:
        return self._max_speed

    @max_speed.setter
    def max_speed(self, value: float):
        if not isinstance(value, (int, float)):
            raise ValidationException("Max speed must be a number.")
        if value <= 0:
            raise ValidationException(f"Max speed must be a positive number, got {value}.")
        self._max_speed = float(value)

    # ── Fuel Level ─────────────────────────────────────────────────────────────
    @property
    def fuel_level(self) -> float:
        return self._fuel_level

    @fuel_level.setter
    def fuel_level(self, value: float):
        if not isinstance(value, (int, float)):
            raise ValidationException("Fuel level must be a number.")
        if value < 0 or value > 100:
            raise ValidationException(
                f"Fuel level must be between 0 and 100, got {value}."
            )
        self._fuel_level = float(value)

    # ── Status ─────────────────────────────────────────────────────────────────
    @property
    def status(self) -> str:
        return self._status

    @property
    def status_history(self) -> list:
        return list(self._status_history)

    @property
    def created_at(self) -> str:
        return self._created_at

    def transition_to(self, new_status: str):
        """Attempt a state transition; raises InvalidTransitionException on failure."""
        if new_status not in VALID_STATES:
            raise InvalidTransitionException(
                f"'{new_status}' is not a valid state. Valid states: {VALID_STATES}"
            )
        allowed = VALID_TRANSITIONS.get(self._status, [])
        if new_status not in allowed:
            raise InvalidTransitionException(
                f"Cannot transition from '{self._status}' to '{new_status}'. "
                f"Allowed transitions: {allowed}"
            )
        old_status = self._status
        self._status = new_status
        self._status_history.append({
            "from": old_status,
            "to": new_status,
            "timestamp": datetime.utcnow().isoformat(),
        })

    # ── Abstract methods ───────────────────────────────────────────────────────
    @abstractmethod
    def vehicle_type(self) -> str:
        pass

    @abstractmethod
    def describe(self) -> str:
        pass

    # ── Dunder methods ─────────────────────────────────────────────────────────
    def __str__(self) -> str:
        return (
            f"{self.vehicle_type()} | {self._brand} {self._model} ({self._year}) "
            f"| Speed: {self._max_speed} km/h | Fuel: {self._fuel_level}% | Status: {self._status}"
        )

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(id={self._id!r}, brand={self._brand!r}, "
            f"model={self._model!r}, year={self._year}, max_speed={self._max_speed}, "
            f"fuel_level={self._fuel_level}, status={self._status!r})"
        )

    def __eq__(self, other) -> bool:
        if not isinstance(other, Vehicle):
            return NotImplemented
        return self._id == other._id

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "type": self.vehicle_type(),
            "brand": self._brand,
            "model": self._model,
            "year": self._year,
            "max_speed": self._max_speed,
            "fuel_level": self._fuel_level,
            "status": self._status,
            "status_history": self._status_history,
            "created_at": self._created_at,
            "description": self.describe(),
        }

    def generate_report(self) -> dict:
        return {
            "id": self._id,
            "vehicle": f"{self._brand} {self._model} ({self._year})",
            "type": self.vehicle_type(),
            "status": self._status,
            "fuel_level": self._fuel_level,
            "transitions": len(self._status_history),
        }

    @staticmethod
    def validate_brand_model(value: str, field: str) -> str:
        """Shared static validator for brand/model fields."""
        if not isinstance(value, str) or not value.strip():
            raise ValidationException(f"{field} must be a non-empty string.")
        if len(value.strip()) < 2:
            raise ValidationException(f"{field} must be at least 2 characters.")
        return value.strip()

    @classmethod
    def from_dict(cls, data: dict):
        """Factory classmethod to reconstruct a vehicle from a dictionary."""
        raise NotImplementedError("Use a concrete subclass's from_dict.")


# ─── Car ───────────────────────────────────────────────────────────────────────

class Car(Vehicle):
    def __init__(self, brand: str, model: str, year: int, max_speed: float,
                 fuel_level: float = 100.0, num_doors: int = 4):
        super().__init__(brand, model, year, max_speed, fuel_level)
        self.num_doors = num_doors

    @property
    def num_doors(self) -> int:
        return self._num_doors

    @num_doors.setter
    def num_doors(self, value: int):
        if not isinstance(value, int) or value not in (2, 3, 4, 5):
            raise ValidationException("num_doors must be 2, 3, 4, or 5.")
        self._num_doors = value

    def vehicle_type(self) -> str:
        return "Car"

    def describe(self) -> str:
        return f"A {self._num_doors}-door car with petrol/diesel engine."

    def to_dict(self) -> dict:
        d = super().to_dict()
        d["num_doors"] = self._num_doors
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "Car":
        obj = cls(
            brand=data["brand"],
            model=data["model"],
            year=data["year"],
            max_speed=data["max_speed"],
            fuel_level=data.get("fuel_level", 100.0),
            num_doors=data.get("num_doors", 4),
        )
        return obj


# ─── ElectricCar ───────────────────────────────────────────────────────────────

class ElectricCar(Vehicle):
    def __init__(self, brand: str, model: str, year: int, max_speed: float,
                 fuel_level: float = 100.0, battery_capacity_kwh: float = 75.0,
                 range_km: float = 400.0):
        super().__init__(brand, model, year, max_speed, fuel_level)
        self.battery_capacity_kwh = battery_capacity_kwh
        self.range_km = range_km

    @property
    def battery_capacity_kwh(self) -> float:
        return self._battery_capacity_kwh

    @battery_capacity_kwh.setter
    def battery_capacity_kwh(self, value: float):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValidationException("battery_capacity_kwh must be a positive number.")
        self._battery_capacity_kwh = float(value)

    @property
    def range_km(self) -> float:
        return self._range_km

    @range_km.setter
    def range_km(self, value: float):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValidationException("range_km must be a positive number.")
        self._range_km = float(value)

    def vehicle_type(self) -> str:
        return "ElectricCar"

    def describe(self) -> str:
        return (
            f"Electric vehicle with {self._battery_capacity_kwh} kWh battery "
            f"and {self._range_km} km range."
        )

    def to_dict(self) -> dict:
        d = super().to_dict()
        d["battery_capacity_kwh"] = self._battery_capacity_kwh
        d["range_km"] = self._range_km
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "ElectricCar":
        return cls(
            brand=data["brand"],
            model=data["model"],
            year=data["year"],
            max_speed=data["max_speed"],
            fuel_level=data.get("fuel_level", 100.0),
            battery_capacity_kwh=data.get("battery_capacity_kwh", 75.0),
            range_km=data.get("range_km", 400.0),
        )


# ─── Truck ─────────────────────────────────────────────────────────────────────

class Truck(Vehicle):
    def __init__(self, brand: str, model: str, year: int, max_speed: float,
                 fuel_level: float = 100.0, payload_tons: float = 10.0,
                 num_axles: int = 2):
        super().__init__(brand, model, year, max_speed, fuel_level)
        self.payload_tons = payload_tons
        self.num_axles = num_axles

    @property
    def payload_tons(self) -> float:
        return self._payload_tons

    @payload_tons.setter
    def payload_tons(self, value: float):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValidationException("payload_tons must be a positive number.")
        self._payload_tons = float(value)

    @property
    def num_axles(self) -> int:
        return self._num_axles

    @num_axles.setter
    def num_axles(self, value: int):
        if not isinstance(value, int) or value < 2:
            raise ValidationException("num_axles must be an integer >= 2.")
        self._num_axles = value

    def vehicle_type(self) -> str:
        return "Truck"

    def describe(self) -> str:
        return (
            f"Heavy truck with {self._payload_tons}t payload capacity "
            f"and {self._num_axles} axles."
        )

    def to_dict(self) -> dict:
        d = super().to_dict()
        d["payload_tons"] = self._payload_tons
        d["num_axles"] = self._num_axles
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "Truck":
        return cls(
            brand=data["brand"],
            model=data["model"],
            year=data["year"],
            max_speed=data["max_speed"],
            fuel_level=data.get("fuel_level", 100.0),
            payload_tons=data.get("payload_tons", 10.0),
            num_axles=data.get("num_axles", 2),
        )


# ─── Vehicle Factory ───────────────────────────────────────────────────────────

VEHICLE_TYPE_MAP = {
    "Car": Car,
    "ElectricCar": ElectricCar,
    "Truck": Truck,
}


def vehicle_from_dict(data: dict) -> Vehicle:
    vtype = data.get("type", "Car")
    cls = VEHICLE_TYPE_MAP.get(vtype)
    if cls is None:
        raise ValidationException(f"Unknown vehicle type: {vtype!r}. Valid: {list(VEHICLE_TYPE_MAP)}")
    return cls.from_dict(data)
