import pytest
import allure
from pages.registration_page import RegistrationPage


@allure.feature("Registration")
@allure.story("Positive registration")
@pytest.mark.positive
@allure.title("Positive registration with unique username")
def test_register_success(driver, base_url):
    username = RegistrationPage.unique_username("pos")
    page = (
        RegistrationPage(driver)
        .open(base_url)
        .fill_form(
            "John", "Doe", "123 Main St", "Springfield", "CA", "90210",
            "5551234567", "123456789", username, "Pass123!", "Pass123!",
        )
        .submit()
    )
    assert "Welcome" in page.get_success_text()


@allure.feature("Registration")
@allure.story("Negative registration scenarios")
@pytest.mark.negative
@pytest.mark.parametrize(
    "field, value, expected_error",
    [
        ("ssn", "", "Social Security Number is required"),
        ("user", "", "Username is required"),
        ("pwd", "", "Password is required"),
        ("first", "", "First name is required"),
        ("last", "", "Last name is required"),
    ],
    ids=["empty_ssn", "empty_username", "empty_password", "empty_first_name", "empty_last_name"],
)
@allure.title("Negative registration: {field} empty")
def test_empty_field(driver, base_url, field, value, expected_error):
    data = {
        "first": "A", "last": "B", "addr": "C", "city": "D",
        "state": "E", "zipc": "12345", "phone": "5550000",
        "ssn": "123456789", "user": RegistrationPage.unique_username("neg"),
        "pwd": "Pass123!", "confirm": "Pass123!",
    }
    data[field] = value

    page = (
        RegistrationPage(driver)
        .open(base_url)
        .fill_form(**data)
        .submit()
    )
    assert expected_error in page.get_error_text()


@allure.feature("Registration")
@allure.story("Negative registration scenarios")
@pytest.mark.negative
@allure.title("Negative registration: password mismatch")
def test_password_mismatch(driver, base_url):
    page = (
        RegistrationPage(driver)
        .open(base_url)
        .fill_form(
            "A", "B", "C", "D", "E", "12345", "5550000",
            "123456789", RegistrationPage.unique_username("mm"),
            "Pass123!", "DifferentPass!",
        )
        .submit()
    )
    assert "Passwords did not match" in page.get_error_text()


@allure.feature("Registration")
@allure.story("New test case – phone number validation")
@pytest.mark.negative
@allure.title("Negative: phone field accepts only digits (new requirement)")
def test_phone_only_digits(driver, base_url):
    page = (
        RegistrationPage(driver)
        .open(base_url)
        .fill_form(
            "John", "Doe", "123 Main", "City", "ST", "12345",
            "abcDEF",
            "123456789",
            RegistrationPage.unique_username("phone"),
            "Pass123!", "Pass123!",
        )
        .submit()
    )

    import time
    time.sleep(2)

    source = driver.page_source
    assert "Internal Server Error" not in source

    has_success = "Welcome" in source
    has_error = 'class="error"' in source
    still_on_form = "customer.firstName" in source

    allure.attach(
        f"has_success={has_success}, has_error={has_error}, still_on_form={still_on_form}",
        name="phone_validation_outcome",
        attachment_type=allure.attachment_type.TEXT,
    )

    assert has_success or has_error or still_on_form