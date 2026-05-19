# 🚗 Car Fleet Manager

A full-stack Python application for managing a vehicle fleet, featuring:
- **OOP architecture** — abstract classes, state machine, composition
- **REST API** — Flask with full CRUD + state transitions
- **Web UI** — Jinja2 templates with login, dashboard, detail view
- **Full test suite** — unit, integration, API, Selenium UI tests

---

## 📁 Project Structure

```
car_fleet_manager/
├── app.py                  # Flask application (API + web routes)
├── models.py               # OOP models: Vehicle, Car, ElectricCar, Truck
├── services.py             # FleetManager, MaintenanceService
├── conftest.py             # Shared pytest fixtures
├── test_fleet.py           # Unit + Integration + API tests
├── test_selenium.py        # Selenium UI tests
├── pytest.ini              # Pytest configuration & markers
├── requirements.txt
├── pages/
│   ├── login_page.py       # Page Object: Login
│   ├── dashboard_page.py   # Page Object: Dashboard
│   └── vehicle_detail_page.py  # Page Object: Detail
└── templates/
    ├── login.html
    ├── dashboard.html
    └── vehicle_detail.html
```

---

## 🚀 Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the Flask application

```bash
python app.py
```

The app runs at **http://localhost:5000**

### 3. Log in

| Username | Password   |
|----------|------------|
| admin    | porsche123 |
| tester   | test123    |

---

## 🧪 Running Tests

### Run all tests (unit + integration — no server needed)

```bash
pytest test_fleet.py -v -m "unit or integration"
```

### Run all test types

```bash
pytest -v
```

### Run only smoke tests

```bash
pytest -m smoke
```

### Run only unit tests

```bash
pytest -m unit
```

### Run only integration tests

```bash
pytest -m integration
```

### Run API tests (Flask must be running)

```bash
python app.py &
pytest -m api -v
```

### Generate HTML report

```bash
pytest --html=report.html --self-contained-html
```

### Run Selenium tests

```bash
pytest test_selenium.py -v
```

### Run only Selenium smoke tests

```bash
pytest -m "smoke and selenium"
```

---

## 🌐 REST API Endpoints

| Method | Endpoint                    | Description               |
|--------|-----------------------------|---------------------------|
| POST   | `/vehicles`                 | Create vehicle            |
| GET    | `/vehicles`                 | List all (filterable)     |
| GET    | `/vehicles/<id>`            | Get vehicle by ID         |
| PUT    | `/vehicles/<id>`            | Update vehicle            |
| DELETE | `/vehicles/<id>`            | Delete vehicle            |
| POST   | `/vehicles/<id>/status`     | Change status             |
| GET    | `/vehicles/report`          | Fleet report              |

### Filter examples

```bash
GET /vehicles?status=available
GET /vehicles?brand=BMW
GET /vehicles?status=in_use&brand=Volvo
```

### Example POST body

```json
{
  "type": "Car",
  "brand": "BMW",
  "model": "M3",
  "year": 2022,
  "max_speed": 290,
  "fuel_level": 85,
  "num_doors": 4
}
```

### Status transition body

```json
{ "status": "in_use" }
```

Valid state machine:
```
available → in_use
available → maintenance
in_use    → maintenance
in_use    → available
maintenance → available
```

---

## 🏗️ Architecture

### OOP Hierarchy

```
Vehicle (ABC, Reportable)
├── Car         — adds num_doors
├── ElectricCar — adds battery_capacity_kwh, range_km
└── Truck       — adds payload_tons, num_axles

FleetManager    — composition (HAS-A Vehicle), full CRUD
MaintenanceService — single responsibility, maintenance logs
```

### Custom Exceptions

| Exception                  | When raised                              |
|----------------------------|------------------------------------------|
| `ValidationException`      | Invalid field values (year, speed, etc.) |
| `VehicleNotFoundException` | Vehicle ID not found                     |
| `InvalidTransitionException` | Illegal state machine transition       |

---

## 🔧 ChromeDriver Setup (for Selenium)

### Option A — webdriver-manager (automatic)

```bash
pip install webdriver-manager
```

Then in your test code (already handled):

```python
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
```

### Option B — Manual

1. Check your Chrome version: `google-chrome --version`
2. Download matching ChromeDriver from https://chromedriver.chromium.org/downloads
3. Place in `/usr/local/bin/` (Linux/Mac) or add to PATH (Windows)

---

## 🖥️ Selenium: Headless vs Visible Browser

**Headless (default, CI-friendly):**

```python
options.add_argument("--headless")
```

**Visible browser** — remove the `--headless` argument in `test_selenium.py`:

```python
# Comment out this line:
# options.add_argument("--headless")
```

---

## 📊 Test Markers Summary

| Marker        | Description                              | Needs server? |
|---------------|------------------------------------------|---------------|
| `unit`        | Pure Python, no I/O                      | No            |
| `integration` | FleetManager + services interactions     | No            |
| `api`         | HTTP requests to Flask API               | Yes (port 5000)|
| `smoke`       | Critical path, run first                 | Depends       |
| `selenium`    | Browser UI tests                         | Yes (port 5000)|

---

## 🧩 Validation Rules

| Field        | Rule                                      |
|--------------|-------------------------------------------|
| `brand`      | Non-empty string, min 2 characters        |
| `model`      | Non-empty string, min 2 characters        |
| `year`       | Integer between 1990 and current year     |
| `max_speed`  | Positive number (> 0)                     |
| `fuel_level` | Float between 0 and 100 (inclusive)       |
