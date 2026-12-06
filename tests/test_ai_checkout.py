import allure
import pytest
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.base_page import BasePage


@allure.feature("Checkout Feature")
class TestCheckout:

    @allure.story("Successful Checkout")
    @allure.title("Test checkout success with valid information")
    def test_checkout_success(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)

        # 1. Đăng nhập
        login_page.open()
        login_page.login("standard_user", "secret_sauce")

        # 2. Thêm sản phẩm vào giỏ hàng
        base_page.click_element((By.ID, "add-to-cart-sauce-labs-backpack"))

        # 3. Mở giỏ hàng
        base_page.click_element((By.CSS_SELECTOR, ".shopping_cart_link"))

        # 4. Nhấn nút Checkout
        base_page.click_element((By.ID, "checkout"))

        # 5. Điền thông tin giao hàng
        base_page.enter_text((By.ID, "first-name"), "Tuyen")
        base_page.enter_text((By.ID, "last-name"), "Nguyen")
        base_page.enter_text((By.ID, "postal-code"), "100000")

        # 6. Nhấn Continue
        base_page.click_element((By.ID, "continue"))

        # 7. Nhấn Finish
        base_page.click_element((By.ID, "finish"))

        # 8. Kiểm tra tiêu đề hoàn tất
        success_message = base_page.get_text((By.CSS_SELECTOR, ".complete-header"))
        assert success_message == "Thank you for your order!", f"Expected 'Thank you for your order!' but got '{success_message}'"

    @allure.story("Checkout Validation Error")
    @allure.title("Test checkout error when First Name is missing")
    def test_checkout_missing_firstname(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)

        # 1. Đăng nhập
        login_page.open()
        login_page.login("standard_user", "secret_sauce")

        # 2. Thêm sản phẩm vào giỏ hàng
        base_page.click_element((By.ID, "add-to-cart-sauce-labs-backpack"))

        # 3. Mở giỏ hàng
        base_page.click_element((By.CSS_SELECTOR, ".shopping_cart_link"))

        # 4. Nhấn nút Checkout
        base_page.click_element((By.ID, "checkout"))

        # 5. Để trống First Name, chỉ điền Last Name và Postal Code
        base_page.enter_text((By.ID, "last-name"), "Nguyen")
        base_page.enter_text((By.ID, "postal-code"), "100000")

        # 6. Nhấn Continue
        base_page.click_element((By.ID, "continue"))

        # 7. Kiểm tra thông báo lỗi xuất hiện
        error_message = base_page.get_text((By.CSS_SELECTOR, "[data-test='error']"))
        assert "Error: First Name is required" in error_message, f"Expected error 'Error: First Name is required' but got '{error_message}'"
