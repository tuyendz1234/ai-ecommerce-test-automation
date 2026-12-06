# file: pages/base_page.py
import os
import time
import allure
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException, TimeoutException, StaleElementReferenceException

class BasePage:
    def find_elements(self, locator):
        with allure.step(f"📋 Tìm danh sách phần tử: {locator}"):
            return self.driver.find_elements(*locator)

    def is_element_displayed(self, locator):
        with allure.step(f"👁️ Kiểm tra hiển thị phần tử: {locator}"):
            try:
                element = self.wait.until(EC.visibility_of_element_located(locator))
                self._highlight(element)
                return element.is_displayed()
            except Exception:
                return False
            
    def __init__(self, driver, timeout=10):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)
        self.timeout = timeout
        # Đọc tốc độ làm chậm từ biến môi trường (mặc định 0 giây)
        self.slow_mo = float(os.getenv("SLOW_MO", "0"))

    def _highlight(self, element):
       """Vẽ viền đỏ nổi bật quanh phần tử đang thao tác."""
       self.driver.execute_script(
            "arguments[0].style.border='3px solid #ff0000'; arguments[0].style.backgroundColor='#fff0f0';",
            element
        )
       if self.slow_mo > 0:
            time.sleep(self.slow_mo)

    def _wait_for_element(self, locator):
        try:
            return self.wait.until(EC.visibility_of_element_located(locator))
        except TimeoutException as e:
            current_url = self.driver.current_url
            raise AssertionError(
                f"TimeoutException: Không tìm thấy phần tử với locator {locator} sau {self.timeout} giây. Current URL: {current_url}"
            ) from e

    def click_element(self, locator):
        with allure.step(f"Click vào phần tử: {locator}"):
            try:
                element = self.wait.until(EC.presence_of_element_located(locator))
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                element = self.wait.until(EC.element_to_be_clickable(locator))
                self._highlight(element)
                try:
                    element.click()
                except ElementClickInterceptedException:
                    self.driver.execute_script("arguments[0].click();", element)
            except TimeoutException as e:
                current_url = self.driver.current_url
                raise AssertionError(
                    f"TimeoutException: Phần tử {locator} không thể click sau {self.timeout} giây. Current URL: {current_url}"
                ) from e

    def enter_text(self, locator, text):
        with allure.step(f"Nhập văn bản '{text}' vào phần tử: {locator}"):
            element = self._wait_for_element(locator)
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            self._highlight(element)
            element.clear()
            element.send_keys(text)

    def get_text(self, locator):
        with allure.step(f"Lấy văn bản từ phần tử: {locator}"):
            element = self._wait_for_element(locator)
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            self._highlight(element)
            return element.text