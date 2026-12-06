import allure
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from pages.login_page import LoginPage
from pages.base_page import BasePage


@allure.feature("Authentication")
@allure.story("Logout")
class TestSession:

    @allure.title("Test Logout Success")
    @allure.description("Kiểm tra chức năng đăng xuất thành công từ Burger Menu trên SauceDemo")
    def test_logout_success(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)
        wait = WebDriverWait(driver, 10)

        # 1. Đăng nhập thành công
        login_page.open()
        login_page.login("standard_user", "secret_sauce")

        # 2. Mở Burger Menu
        menu_btn_locator = (By.ID, "react-burger-menu-btn")
        base_page.click_element(menu_btn_locator)

        # 3. Đợi sidebar mở ra và nhấn vào nút Logout
        logout_link_locator = (By.ID, "logout_sidebar_link")
        wait.until(EC.element_to_be_clickable(logout_link_locator))
        base_page.click_element(logout_link_locator)

        # 4. Kiểm tra hệ thống quay về trang đăng nhập và hiển thị nút login-button
        login_btn_locator = (By.ID, "login-button")
        login_button = wait.until(EC.visibility_of_element_located(login_btn_locator))

        assert login_button.is_displayed(), "Nút đăng nhập không hiển thị sau khi đăng xuất"
        assert "inventory" not in driver.current_url, "Hệ thống vẫn ở trang inventory sau khi đăng xuất"
