"""Page Object Model — Vehicle Detail Page"""

from selenium.webdriver.common.by import By

BASE_URL = "http://localhost:5000"


class VehicleDetailPage:
    def __init__(self, driver):
        self.driver = driver

    def open(self, vehicle_id: str):
        self.driver.get(f"{BASE_URL}/vehicles/{vehicle_id}/detail")
        return self

    def get_current_status(self) -> str:
        try:
            el = self.driver.find_element(By.ID, "current-status")
            return el.text.strip()
        except Exception:
            return ""

    def get_brand(self) -> str:
        try:
            el = self.driver.find_element(By.ID, "detail-brand")
            return el.text.strip()
        except Exception:
            return ""

    def get_model(self) -> str:
        try:
            el = self.driver.find_element(By.ID, "detail-model")
            return el.text.strip()
        except Exception:
            return ""

    def click_back(self):
        self.driver.find_element(By.ID, "back-btn").click()
        return self

    def get_vehicle_type(self) -> str:
        try:
            el = self.driver.find_element(By.ID, "vehicle-type")
            return el.text.strip()
        except Exception:
            return ""
