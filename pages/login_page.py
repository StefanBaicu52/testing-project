"""Page Object Model — Login Page"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "http://localhost:5000"


class LoginPage:
    def __init__(self, driver):
        self.driver = driver

    def open(self):
        self.driver.get(f"{BASE_URL}/login")
        return self

    def enter_username(self, text: str):
        el = self.driver.find_element(By.ID, "username")
        el.clear()
        el.send_keys(text)
        return self

    def enter_password(self, text: str):
        el = self.driver.find_element(By.ID, "password")
        el.clear()
        el.send_keys(text)
        return self

    def click_login(self):
        self.driver.find_element(By.ID, "login-btn").click()
        return self

    def login(self, username: str, password: str):
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()
        return self

    def get_error_message(self) -> str:
        try:
            el = self.driver.find_element(By.ID, "error-div")
            return el.text.strip()
        except Exception:
            return ""

    def is_error_displayed(self) -> bool:
        try:
            el = self.driver.find_element(By.ID, "error-div")
            style = el.get_attribute("style") or ""
            # It's visible if display is not 'none'
            return "none" not in style and el.text.strip() != ""
        except Exception:
            return False

    def get_title(self) -> str:
        return self.driver.title
