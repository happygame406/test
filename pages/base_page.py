import allure
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import config


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.EXPLICIT_WAIT)

    @allure.step("Open URL: {url}")
    def open(self, url):
        self.driver.get(url)
        return self

    @allure.step("Find visible element: {locator}")
    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    @allure.step("Input text into {locator}")
    def type(self, locator, text):
        el = self.wait.until(EC.element_to_be_clickable(locator))
        el.clear()
        el.send_keys(text)
        return self

    @allure.step("Click element: {locator}")
    def click(self, locator):
        el = self.wait.until(EC.element_to_be_clickable(locator))
        el.click()
        return self

    @allure.step("Wait for any of elements")
    def wait_any_visible(self, *locators):
        def _any(d):
            for loc in locators:
                els = d.find_elements(*loc)
                if els and els[0].is_displayed():
                    return els[0]
            return False
        return self.wait.until(_any)