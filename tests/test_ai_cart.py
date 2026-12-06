import allure
import pytest
from selenium.webdriver.common.by import By
from pages.base_page import BasePage
from pages.login_page import LoginPage


@allure.feature("Giỏ hàng (Cart)")
class TestAddToCart:
    # Locators
    ADD_TO_CART_BACKPACK_BUTTON = (By.ID, "add-to-cart-sauce-labs-backpack")
    SHOPPING_CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    SHOPPING_CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    CART_ITEM_NAME = (By.CSS_SELECTOR, ".cart_item [data-test='inventory-item-name']")

    @allure.story("Thêm sản phẩm Sauce Labs Backpack vào giỏ hàng thành công")
    def test_add_backpack_to_cart_successfully(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)

        with allure.step("1. Điều hướng đến trang đăng nhập và đăng nhập với tài khoản 'standard_user'"):
            login_page.open()
            login_page.login("standard_user", "secret_sauce")

        with allure.step("2. Nhấn nút 'Add to cart' của sản phẩm 'Sauce Labs Backpack'"):
            base_page.click_element(self.ADD_TO_CART_BACKPACK_BUTTON)

        with allure.step("3. Kiểm tra biểu tượng số lượng trên giỏ hàng hiển thị đúng số '1'"):
            badge_text = base_page.get_text(self.SHOPPING_CART_BADGE)
            assert badge_text == "1", f"Kỳ vọng badge giỏ hàng là '1' nhưng nhận được '{badge_text}'"

        with allure.step("4. Nhấn vào icon giỏ hàng và kiểm tra tên sản phẩm trong giỏ"):
            base_page.click_element(self.SHOPPING_CART_LINK)
            cart_item_name = base_page.get_text(self.CART_ITEM_NAME)
            assert cart_item_name == "Sauce Labs Backpack", (
                f"Kỳ vọng sản phẩm trong giỏ là 'Sauce Labs Backpack' nhưng nhận được '{cart_item_name}'"
            )
