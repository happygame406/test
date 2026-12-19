import allure
import uuid
from selenium.webdriver.common.by import By

from .base_page import BasePage


class RegistrationPage(BasePage):
    FIRST_NAME = (By.ID, "customer.firstName")
    LAST_NAME = (By.ID, "customer.lastName")
    ADDRESS = (By.ID, "customer.address.street")
    CITY = (By.ID, "customer.address.city")
    STATE = (By.ID, "customer.address.state")
    ZIP = (By.ID, "customer.address.zipCode")
    PHONE = (By.ID, "customer.phoneNumber")
    SSN = (By.ID, "customer.ssn")
    USERNAME = (By.ID, "customer.username")
    PASSWORD = (By.ID, "customer.password")
    CONFIRM = (By.ID, "repeatedPassword")
    REGISTER_BTN = (By.XPATH, "//input[@value='Register']")

    SUCCESS_MSG = (By.XPATH, "//h1[contains(text(),'Welcome')]")
    ERROR_MSG = (By.XPATH, "//span[@class='error']")
    ERROR_MSGS = (By.XPATH, "//span[@class='error']")

    @allure.step("Fill registration form")
    def fill_form(self, first, last, addr, city, state, zipc, phone, ssn, user, pwd, confirm):
        self.type(self.FIRST_NAME, first)
        self.type(self.LAST_NAME, last)
        self.type(self.ADDRESS, addr)
        self.type(self.CITY, city)
        self.type(self.STATE, state)
        self.type(self.ZIP, zipc)
        self.type(self.PHONE, phone)
        self.type(self.SSN, ssn)
        self.type(self.USERNAME, user)
        self.type(self.PASSWORD, pwd)
        self.type(self.CONFIRM, confirm)
        return self

    @allure.step("Click Register button")
    def submit(self):
        self.click(self.REGISTER_BTN)
        return self

    @allure.step("Get success message")
    def get_success_text(self):
        return self.find(self.SUCCESS_MSG).text

    @allure.step("Get error message")
    def get_error_text(self):
        return self.find(self.ERROR_MSG).text

    @allure.step("Get all error messages")
    def get_all_errors(self):
        els = self.driver.find_elements(*self.ERROR_MSGS)
        return [el.text for el in els if el.is_displayed()]

    @staticmethod
    def unique_username(prefix="user"):
        return f"{prefix}_{uuid.uuid4().hex[:8]}"