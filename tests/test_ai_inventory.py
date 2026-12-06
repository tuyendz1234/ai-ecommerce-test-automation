import allure
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.login_page import LoginPage
from pages.base_page import BasePage


@allure.feature("Inventory and Cart Management")
class TestInventory:

    @allure.story("Remove product from cart")
    def test_remove_product_from_cart(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)
        wait = WebDriverWait(driver, 10)

        login_page.open()
        login_page.login("standard_user", "secret_sauce")
        wait.until(EC.url_contains("inventory.html"))

        add_to_cart_btn = (By.ID, "add-to-cart-sauce-labs-backpack")
        cart_badge = (By.CSS_SELECTOR, ".shopping_cart_badge")
        cart_link = (By.CSS_SELECTOR, ".shopping_cart_link")
        remove_btn = (By.ID, "remove-sauce-labs-backpack")
        cart_item = (By.CSS_SELECTOR, ".cart_item")

        base_page.click_element(add_to_cart_btn)
        wait.until(EC.visibility_of_element_located(cart_badge))

        base_page.click_element(cart_link)
        wait.until(EC.url_contains("cart.html"))
        wait.until(EC.visibility_of_element_located(cart_item))

        base_page.click_element(remove_btn)
        wait.until(EC.invisibility_of_element_located(cart_item))

        cart_items = driver.find_elements(*cart_item)
        assert len(cart_items) == 0, "Sản phẩm vẫn còn trong giỏ hàng!"

    @allure.story("Sort products by price low to high")
    def test_sort_products_low_to_high(self, driver):
        login_page = LoginPage(driver)
        wait = WebDriverWait(driver, 10)

        login_page.open()
        login_page.login("standard_user", "secret_sauce")
        wait.until(EC.url_contains("inventory.html"))

        sort_dropdown_elem = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".product_sort_container"))
        )
        select = Select(sort_dropdown_elem)
        select.select_by_value("lohi")

        price_elements = driver.find_elements(By.CSS_SELECTOR, ".inventory_item_price")
        prices = [float(el.text.replace("$", "")) for el in price_elements]

        assert prices == sorted(prices), "Danh sách giá sản phẩm không được sắp xếp tăng dần!"