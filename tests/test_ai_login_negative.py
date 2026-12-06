import pytest
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.login_page import LoginPage


@allure.feature("Authentication")
@allure.story("Negative Login Scenarios")
class TestLoginNegative:

    ERROR_MESSAGE_LOCATOR = (By.CSS_SELECTOR, "h3[data-test='error']")

    @allure.title("Test Login with Wrong Password")
    def test_login_wrong_password(self, driver):
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login("standard_user", "wrong_password")
        
        error_text = login_page.get_text(self.ERROR_MESSAGE_LOCATOR)
        assert "Username and password do not match any user in this service" in error_text

    @allure.title("Test Login with Empty Username")
    def test_login_empty_username(self, driver):
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login("", "secret_sauce")
        
        error_text = login_page.get_text(self.ERROR_MESSAGE_LOCATOR)
        assert "Username is required" in error_text

    @allure.title("Test Login with Empty Password")
    def test_login_empty_password(self, driver):
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login("standard_user", "")
        
        error_text = login_page.get_text(self.ERROR_MESSAGE_LOCATOR)
        assert "Password is required" in error_text

    @allure.title("Test Login with Performance Glitch User")
    def test_login_performance_glitch_user(self, driver):
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login("performance_glitch_user", "secret_sauce")
        
        WebDriverWait(driver, 10).until(
            EC.url_contains("/inventory.html")
        )
        assert "/inventory.html" in driver.current_url
