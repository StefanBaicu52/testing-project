"""Page Object Model — Dashboard Page"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import time

BASE_URL = "http://localhost:5000"


class DashboardPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def open(self):
        self.driver.get(f"{BASE_URL}/dashboard")
        return self

    def get_vehicle_count(self) -> int:
        try:
            rows = self.driver.find_elements(By.CSS_SELECTOR, "#vehicles-tbody tr[id^='row-']")
            return len(rows)
        except Exception:
            return 0

    def click_add_vehicle(self):
        self.driver.find_element(By.CSS_SELECTOR, ".add-btn").click()
        self.wait.until(EC.visibility_of_element_located((By.ID, "add-modal")))
        return self

    def fill_vehicle_form(self, brand: str, model: str, year: int, speed: float,
                          vtype: str = "Car", fuel: float = 100.0):
        self.driver.find_element(By.ID, "add-brand").clear()
        self.driver.find_element(By.ID, "add-brand").send_keys(brand)
        self.driver.find_element(By.ID, "add-model").clear()
        self.driver.find_element(By.ID, "add-model").send_keys(model)
        self.driver.find_element(By.ID, "add-year").clear()
        self.driver.find_element(By.ID, "add-year").send_keys(str(year))
        self.driver.find_element(By.ID, "add-speed").clear()
        self.driver.find_element(By.ID, "add-speed").send_keys(str(speed))
        self.driver.find_element(By.ID, "add-fuel").clear()
        self.driver.find_element(By.ID, "add-fuel").send_keys(str(fuel))
        select = Select(self.driver.find_element(By.ID, "add-type"))
        select.select_by_value(vtype)
        return self

    def submit_form(self):
        self.driver.find_element(By.CSS_SELECTOR, "#add-modal .submit-btn").click()
        return self

    def click_delete(self, vehicle_id: str):
        row = self.driver.find_element(By.ID, f"row-{vehicle_id}")
        btn = row.find_element(By.XPATH, ".//button[contains(text(),'Delete')]")
        btn.click()
        # Handle confirm dialog
        try:
            alert = self.driver.switch_to.alert
            alert.accept()
        except Exception:
            pass
        return self

    def click_edit(self, vehicle_id: str):
        row = self.driver.find_element(By.ID, f"row-{vehicle_id}")
        btn = row.find_element(By.XPATH, ".//button[contains(text(),'Edit')]")
        btn.click()
        return self

    def click_change_status(self, vehicle_id: str):
        row = self.driver.find_element(By.ID, f"row-{vehicle_id}")
        btn = row.find_element(By.XPATH, ".//button[contains(text(),'Status')]")
        btn.click()
        self.wait.until(EC.visibility_of_element_located((By.ID, "status-modal")))
        return self

    def search_by_brand(self, text: str):
        inp = self.driver.find_element(By.ID, "brand-search")
        inp.clear()
        inp.send_keys(text)
        # Wait for debounced filter
        time.sleep(0.8)
        return self

    def filter_by_status(self, status: str):
        select = Select(self.driver.find_element(By.ID, "status-select"))
        select.select_by_value(status)
        self.wait.until(EC.staleness_of(self.driver.find_element(By.TAG_NAME, "body")))
        return self

    def get_vehicle_brands(self) -> list:
        rows = self.driver.find_elements(By.CSS_SELECTOR, "#vehicles-tbody tr[id^='row-']")
        brands = []
        for row in rows:
            try:
                brand = row.find_element(By.CSS_SELECTOR, "td:first-child div:first-child").text
                brands.append(brand)
            except Exception:
                pass
        return brands

    def get_modal_error(self) -> str:
        try:
            el = self.driver.find_element(By.ID, "add-error")
            return el.text.strip()
        except Exception:
            return ""

    def is_modal_error_visible(self) -> bool:
        try:
            el = self.driver.find_element(By.ID, "add-error")
            return "visible" in (el.get_attribute("class") or "")
        except Exception:
            return False

    def wait_for_table_update(self, expected_count: int, timeout: int = 10):
        WebDriverWait(self.driver, timeout).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "#vehicles-tbody tr[id^='row-']")) == expected_count
        )
        return self
