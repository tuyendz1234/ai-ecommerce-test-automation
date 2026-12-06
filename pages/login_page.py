# file: pages/login_page.py

from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class LoginPage(BasePage):
    """Quản lý các phần tử và hành động trên trang đăng nhập SauceDemo."""
    
    URL = "https://www.saucedemo.com/"

    # Khai báo Locators theo chuẩn Page Object Model
    TXT_USERNAME = (By.ID, "user-name")
    TXT_PASSWORD = (By.ID, "password")
    BTN_LOGIN = (By.ID, "login-button")
    LBL_ERROR = (By.CSS_SELECTOR, "h3[data-test='error']")

    def open(self):
        """Mở trang đăng nhập."""
        self.driver.get(self.URL)

    def login(self, username, password):
        """Thực hiện đăng nhập với tài khoản và mật khẩu được cung cấp."""
        self.enter_text(self.TXT_USERNAME, username)
        self.enter_text(self.TXT_PASSWORD, password)
        self.click_element(self.BTN_LOGIN)

    def get_error_message(self):
        """Lấy thông báo lỗi khi đăng nhập thất bại."""
        return self.get_text(self.LBL_ERROR)