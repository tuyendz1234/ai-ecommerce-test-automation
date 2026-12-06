# file: tests/test_login.py

import pytest
import allure
from pages.login_page import LoginPage

@allure.feature("Xác thực người dùng")
class TestLogin:

    @allure.story("Đăng nhập thành công với tài khoản chuẩn")
    def test_login_success(self, driver):
        login_page = LoginPage(driver)
        login_page.open()
        
        # Tài khoản chuẩn của SauceDemo
        login_page.login("standard_user", "secret_sauce")
        
        # Kiểm tra chuyển hướng thành công tới trang danh sách sản phẩm
        assert "inventory.html" in driver.current_url

    @allure.story("Đăng nhập thất bại khi tài khoản bị khóa")
    def test_login_locked_user(self, driver):
        login_page = LoginPage(driver)
        login_page.open()
        
        # Tài khoản bị khóa của SauceDemo
        login_page.login("locked_out_user", "secret_sauce")
        
        # Kiểm tra thông báo lỗi hiển thị chính xác
        error_msg = login_page.get_error_message()
        assert "Sorry, this user has been locked out." in error_msg