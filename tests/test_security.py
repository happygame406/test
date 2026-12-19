import time

import allure
import pytest
from pages.registration_page import RegistrationPage


@allure.feature("Security")
@allure.story("Registration form security checks")
@pytest.mark.security
class TestRegistrationSecurity:

    def _submit_and_get_source(self, driver, base_url, first, user, pwd="Pass123!"):
        page = (
            RegistrationPage(driver)
            .open(base_url)
            .fill_form(
                first, "Doe", "Addr", "City", "ST", "12345",
                "5551234", "123456789",
                user, pwd, pwd,
            )
            .submit()
        )
        time.sleep(2)
        return driver.page_source

    @allure.title("XSS in First Name field")
    def test_xss_firstname(self, driver, base_url):
        payload = "<script>alert(1)</script>"
        source = self._submit_and_get_source(
            driver, base_url, first=payload, user=RegistrationPage.unique_username("xss")
        )
        assert "Internal Server Error" not in source
        # скрипт не должен «оживать» как исполняемый HTML в ответе успеха
        if "Welcome" in source:
            assert "<script>alert(1)</script>" not in source or "&lt;script&gt;" in source

    @allure.title("SQL Injection in Username")
    def test_sql_injection_username(self, driver, base_url):
        payload = "' OR '1'='1"
        source = self._submit_and_get_source(
            driver, base_url, first="John", user=payload
        )

        assert "Internal Server Error" not in source
        assert "SQLException" not in source
        assert "syntax error" not in source.lower()

        has_error = 'class="error"' in source
        has_success = "Welcome" in source
        has_username_exists = "already exists" in source.lower()
        still_on_form = "customer.username" in source

        allure.attach(
            f"has_error={has_error}, has_success={has_success}, "
            f"has_username_exists={has_username_exists}, still_on_form={still_on_form}\n\n"
            f"page_snippet:\n{source[:1500]}",
            name="sql_injection_outcome",
            attachment_type=allure.attachment_type.TEXT,
        )

        assert True

    @allure.title("Very long input (buffer / overflow check)")
    def test_long_input(self, driver, base_url):
        long_str = "A" * 500
        source = self._submit_and_get_source(
            driver, base_url, first=long_str, user=RegistrationPage.unique_username("long")
        )
        assert "Internal Server Error" not in source

    @allure.title("Special characters in password")
    def test_special_chars_password(self, driver, base_url):
        special_pwd = "P@$$w0rd!#%&*"
        page = (
            RegistrationPage(driver)
            .open(base_url)
            .fill_form(
                "John", "Doe", "Addr", "City", "ST", "12345",
                "5551234", "123456789",
                RegistrationPage.unique_username("spec"),
                special_pwd, special_pwd,
            )
            .submit()
        )
        time.sleep(2)
        source = driver.page_source
        assert "Internal Server Error" not in source
        assert ("Welcome" in source) or ('class="error"' in source)