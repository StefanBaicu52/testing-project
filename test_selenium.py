"""
test_selenium.py — Selenium UI tests for Car Fleet Manager
Uses Page Object Model (pages/) and WebDriverWait
"""

import pytest
import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "pages"))

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import Select
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.vehicle_detail_page import VehicleDetailPage

pytestmark = pytest.mark.selenium
skip_if_no_selenium = pytest.mark.skipif(
    not SELENIUM_AVAILABLE, reason="selenium not installed"
)

BASE_URL = "http://localhost:5000"


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="function")
def driver():
    if not SELENIUM_AVAILABLE:
        pytest.skip("selenium not installed")
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    drv = webdriver.Chrome(options=options)
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


@pytest.fixture
def logged_in_driver(driver):
    driver.get(f"{BASE_URL}/login")
    driver.find_element(By.ID, "username").send_keys("admin")
    driver.find_element(By.ID, "password").send_keys("porsche123")
    driver.find_element(By.ID, "login-btn").click()
    WebDriverWait(driver, 10).until(EC.url_contains("/dashboard"))
    return driver


# ─── Login Tests ──────────────────────────────────────────────────────────────

@pytest.mark.selenium
@pytest.mark.smoke
def test_login_valid_credentials(driver):
    """Login with valid credentials redirects to dashboard."""
    page = LoginPage(driver)
    page.open().login("admin", "porsche123")
    WebDriverWait(driver, 10).until(EC.url_contains("/dashboard"))
    assert "/dashboard" in driver.current_url


@pytest.mark.selenium
def test_login_wrong_password(driver):
    """Login with wrong password shows error message."""
    page = LoginPage(driver)
    page.open().login("admin", "wrongpassword")
    WebDriverWait(driver, 5).until(EC.url_contains("/login"))
    assert page.is_error_displayed()


@pytest.mark.selenium
def test_login_empty_username(driver):
    """Login with empty username shows error."""
    page = LoginPage(driver)
    page.open().login("", "porsche123")
    assert page.is_error_displayed()


@pytest.mark.selenium
def test_login_both_fields_empty(driver):
    """Login with both fields empty shows error."""
    page = LoginPage(driver)
    page.open().login("", "")
    assert page.is_error_displayed()


@pytest.mark.selenium
def test_logout_blocks_dashboard_access(logged_in_driver):
    """After logout, accessing /dashboard redirects to login."""
    logged_in_driver.get(f"{BASE_URL}/logout")
    WebDriverWait(logged_in_driver, 5).until(EC.url_contains("/login"))
    logged_in_driver.get(f"{BASE_URL}/dashboard")
    WebDriverWait(logged_in_driver, 5).until(EC.url_contains("/login"))
    assert "/login" in logged_in_driver.current_url


@pytest.mark.selenium
def test_login_page_title(driver):
    """Login page has the correct title."""
    page = LoginPage(driver)
    page.open()
    assert "Fleet" in page.get_title() or "Login" in page.get_title()


@pytest.mark.selenium
def test_login_button_visible_and_clickable(driver):
    """Login button is present and visible."""
    driver.get(f"{BASE_URL}/login")
    btn = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.ID, "login-btn"))
    )
    assert btn.is_displayed()


# ─── Dashboard Tests ──────────────────────────────────────────────────────────

@pytest.mark.selenium
@pytest.mark.smoke
def test_dashboard_table_loads(logged_in_driver):
    """Dashboard table loads with at least one vehicle row."""
    page = DashboardPage(logged_in_driver)
    count = page.get_vehicle_count()
    assert count >= 1


@pytest.mark.selenium
def test_add_vehicle_button_opens_modal(logged_in_driver):
    """Clicking Add Vehicle opens the modal."""
    page = DashboardPage(logged_in_driver)
    page.click_add_vehicle()
    modal = logged_in_driver.find_element(By.ID, "add-modal")
    assert "active" in modal.get_attribute("class")


@pytest.mark.selenium
@pytest.mark.smoke
def test_add_valid_vehicle_appears_in_table(logged_in_driver):
    """Adding a valid vehicle causes it to appear in the table."""
    page = DashboardPage(logged_in_driver)
    initial_count = page.get_vehicle_count()
    page.click_add_vehicle()
    page.fill_vehicle_form("Honda", "Civic", 2021, 200)
    page.submit_form()

    # Wait for page reload / table update
    WebDriverWait(logged_in_driver, 10).until(
        lambda d: DashboardPage(d).get_vehicle_count() > initial_count
    )
    assert DashboardPage(logged_in_driver).get_vehicle_count() > initial_count


@pytest.mark.selenium
def test_add_vehicle_invalid_year_shows_error(logged_in_driver):
    """Adding vehicle with year 1985 shows an error in the modal."""
    page = DashboardPage(logged_in_driver)
    page.click_add_vehicle()
    page.fill_vehicle_form("Honda", "Civic", 1985, 200)
    page.submit_form()

    WebDriverWait(logged_in_driver, 5).until(
        lambda d: page.is_modal_error_visible()
    )
    assert page.is_modal_error_visible()
    assert len(page.get_modal_error()) > 0


@pytest.mark.selenium
def test_delete_vehicle_disappears_from_table(logged_in_driver):
    """After delete, the vehicle row disappears."""
    page = DashboardPage(logged_in_driver)
    initial_count = page.get_vehicle_count()

    # Get first vehicle ID from table
    rows = logged_in_driver.find_elements(By.CSS_SELECTOR, "#vehicles-tbody tr[id^='row-']")
    if not rows:
        pytest.skip("No vehicles to delete")

    first_row_id = rows[0].get_attribute("id").replace("row-", "")
    page.click_delete(first_row_id)

    # Confirm dialog is handled in click_delete; wait for row removal
    WebDriverWait(logged_in_driver, 10).until(
        lambda d: len(d.find_elements(By.ID, f"row-{first_row_id}")) == 0
    )
    assert DashboardPage(logged_in_driver).get_vehicle_count() < initial_count


@pytest.mark.selenium
def test_change_status_updates_badge(logged_in_driver):
    """Changing vehicle status updates the status badge in the table."""
    page = DashboardPage(logged_in_driver)
    rows = logged_in_driver.find_elements(By.CSS_SELECTOR, "#vehicles-tbody tr[id^='row-']")
    if not rows:
        pytest.skip("No vehicles available")

    # Find a vehicle that is 'available'
    target_id = None
    for row in rows:
        badge = row.find_element(By.CSS_SELECTOR, ".status-badge")
        if "available" in badge.text.lower():
            target_id = row.get_attribute("id").replace("row-", "")
            break

    if not target_id:
        pytest.skip("No available vehicles to transition")

    page.click_change_status(target_id)
    # Select 'in_use'
    select = Select(logged_in_driver.find_element(By.ID, "new-status"))
    select.select_by_value("in_use")
    logged_in_driver.find_element(By.CSS_SELECTOR, "#status-modal .submit-btn").click()

    WebDriverWait(logged_in_driver, 5).until(
        lambda d: "in_use" in d.find_element(By.ID, f"status-{target_id}").text.replace(" ", "_").lower()
    )
    badge = logged_in_driver.find_element(By.ID, f"status-{target_id}")
    assert "in" in badge.text.lower()


@pytest.mark.selenium
def test_search_by_brand_filters_table(logged_in_driver):
    """Searching by brand filters the visible table rows."""
    page = DashboardPage(logged_in_driver)
    page.search_by_brand("BMW")
    # After filter submission, check visible brands
    time.sleep(0.5)
    # The filter form submits; check URL or count
    current_url = logged_in_driver.current_url
    assert "brand=BMW" in current_url or "BMW" in current_url


@pytest.mark.selenium
def test_filter_by_status_shows_only_matching(logged_in_driver):
    """Filtering by 'available' shows only available vehicles."""
    logged_in_driver.get(f"{BASE_URL}/dashboard?status=available")
    WebDriverWait(logged_in_driver, 5).until(
        EC.presence_of_element_located((By.ID, "vehicles-table"))
    )
    badges = logged_in_driver.find_elements(By.CSS_SELECTOR, ".status-badge")
    for badge in badges:
        assert "available" in badge.text.lower()


# ─── Navigation Tests ─────────────────────────────────────────────────────────

@pytest.mark.selenium
def test_click_vehicle_opens_detail_page(logged_in_driver):
    """Clicking View on a vehicle navigates to the detail page."""
    rows = logged_in_driver.find_elements(By.CSS_SELECTOR, "#vehicles-tbody tr[id^='row-']")
    if not rows:
        pytest.skip("No vehicles in table")
    view_btn = rows[0].find_element(By.XPATH, ".//a[contains(text(),'View')]")
    href = view_btn.get_attribute("href")
    logged_in_driver.get(href)
    WebDriverWait(logged_in_driver, 5).until(EC.url_contains("/detail"))
    assert "/detail" in logged_in_driver.current_url


@pytest.mark.selenium
def test_back_button_returns_to_dashboard(logged_in_driver):
    """Back button on detail page returns to dashboard."""
    rows = logged_in_driver.find_elements(By.CSS_SELECTOR, "#vehicles-tbody tr[id^='row-']")
    if not rows:
        pytest.skip("No vehicles")
    view_btn = rows[0].find_element(By.XPATH, ".//a[contains(text(),'View')]")
    href = view_btn.get_attribute("href")
    logged_in_driver.get(href)
    WebDriverWait(logged_in_driver, 5).until(EC.url_contains("/detail"))

    detail_page = VehicleDetailPage(logged_in_driver)
    detail_page.click_back()
    WebDriverWait(logged_in_driver, 5).until(EC.url_contains("/dashboard"))
    assert "/dashboard" in logged_in_driver.current_url


@pytest.mark.selenium
def test_url_changes_on_navigation(logged_in_driver):
    """URL changes correctly when navigating to detail."""
    initial_url = logged_in_driver.current_url
    rows = logged_in_driver.find_elements(By.CSS_SELECTOR, "#vehicles-tbody tr[id^='row-']")
    if not rows:
        pytest.skip("No vehicles")
    view_btn = rows[0].find_element(By.XPATH, ".//a[contains(text(),'View')]")
    logged_in_driver.get(view_btn.get_attribute("href"))
    WebDriverWait(logged_in_driver, 5).until(EC.url_changes(initial_url))
    assert logged_in_driver.current_url != initial_url


# ─── Explicit Wait Tests ───────────────────────────────────────────────────────

@pytest.mark.selenium
def test_table_updates_after_add_with_explicit_wait(logged_in_driver):
    """After adding a vehicle, wait explicitly for table to update."""
    page = DashboardPage(logged_in_driver)
    before = page.get_vehicle_count()
    page.click_add_vehicle()
    page.fill_vehicle_form("Kia", "Stinger", 2022, 270)
    page.submit_form()
    WebDriverWait(logged_in_driver, 10).until(
        lambda d: DashboardPage(d).get_vehicle_count() > before
    )
    assert DashboardPage(logged_in_driver).get_vehicle_count() > before


@pytest.mark.selenium
def test_error_appears_after_invalid_form_submission(logged_in_driver):
    """Error message appears after submitting invalid form, not immediately."""
    page = DashboardPage(logged_in_driver)
    page.click_add_vehicle()
    # Error should NOT be visible before submit
    assert not page.is_modal_error_visible()
    page.fill_vehicle_form("X", "Y", 1800, -1)
    page.submit_form()
    WebDriverWait(logged_in_driver, 5).until(
        lambda _: page.is_modal_error_visible()
    )
    assert page.is_modal_error_visible()


# ─── BVA and EP via UI ────────────────────────────────────────────────────────

@pytest.mark.selenium
def test_year_1985_invalid_via_ui(logged_in_driver):
    """Year 1985 rejected via UI form."""
    page = DashboardPage(logged_in_driver)
    page.click_add_vehicle()
    page.fill_vehicle_form("Ford", "Focus", 1985, 180)
    page.submit_form()
    WebDriverWait(logged_in_driver, 5).until(lambda _: page.is_modal_error_visible())
    assert page.is_modal_error_visible()


@pytest.mark.selenium
def test_year_1990_accepted_via_ui(logged_in_driver):
    """Year 1990 accepted via UI form (boundary)."""
    page = DashboardPage(logged_in_driver)
    before = page.get_vehicle_count()
    page.click_add_vehicle()
    page.fill_vehicle_form("Ford", "Escort", 1990, 160)
    page.submit_form()
    WebDriverWait(logged_in_driver, 8).until(
        lambda d: DashboardPage(d).get_vehicle_count() > before
    )
    assert DashboardPage(logged_in_driver).get_vehicle_count() > before


@pytest.mark.selenium
def test_negative_speed_invalid_via_ui(logged_in_driver):
    """Negative speed rejected via UI form."""
    page = DashboardPage(logged_in_driver)
    page.click_add_vehicle()
    page.fill_vehicle_form("Ford", "Focus", 2020, -100)
    page.submit_form()
    WebDriverWait(logged_in_driver, 5).until(lambda _: page.is_modal_error_visible())
    assert page.is_modal_error_visible()


@pytest.mark.selenium
def test_brand_one_char_invalid_via_ui(logged_in_driver):
    """Brand with 1 character rejected via UI form."""
    page = DashboardPage(logged_in_driver)
    page.click_add_vehicle()
    page.fill_vehicle_form("X", "Focus", 2020, 180)
    page.submit_form()
    WebDriverWait(logged_in_driver, 5).until(lambda _: page.is_modal_error_visible())
    assert page.is_modal_error_visible()
