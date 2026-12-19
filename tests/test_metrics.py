import time

import allure
import pytest

from conftest import record_metric
from pages.registration_page import RegistrationPage


@allure.feature("Metrics")
@allure.story("Performance metrics of registration flow")
@pytest.mark.metrics
@allure.title("Collect page load and form response metrics")
def test_collect_metrics(driver, base_url, request):
    browser = "unknown"
    if hasattr(request.node, "callspec") and request.node.callspec is not None:
        browser = str(request.node.callspec.params.get("driver", "unknown"))
    test_name = request.node.name

    page = RegistrationPage(driver)

    start = time.perf_counter()
    page.open(base_url)
    page.find(RegistrationPage.FIRST_NAME)
    load_ms = (time.perf_counter() - start) * 1000
    record_metric("page_load_time", load_ms, browser=browser, test_name=test_name)

    username = RegistrationPage.unique_username("metric")
    start = time.perf_counter()
    page.fill_form(
        "John", "Doe", "123 Main", "City", "ST", "12345",
        "5551234", "123456789", username, "Pass123!", "Pass123!",
    )
    fill_ms = (time.perf_counter() - start) * 1000
    record_metric("form_fill_time", fill_ms, browser=browser, test_name=test_name)

    start = time.perf_counter()
    page.submit()
    page.wait_any_visible(
        RegistrationPage.SUCCESS_MSG,
        RegistrationPage.ERROR_MSG,
        RegistrationPage.REGISTER_BTN,
    )
    response_ms = (time.perf_counter() - start) * 1000
    record_metric("form_response_time", response_ms, browser=browser, test_name=test_name)

    source = driver.page_source
    assert "Internal Server Error" not in source
    assert ("Welcome" in source) or len(page.get_all_errors()) > 0 or "Register" in source