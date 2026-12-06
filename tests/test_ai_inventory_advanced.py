import allure
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from pages.login_page import LoginPage
from pages.base_page import BasePage


@allure.feature("Inventory Advanced")
class TestInventoryAdvanced:

    @allure.story("Sort Products Z to A")
    def test_sort_products_z_to_a(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)

        login_page.open()
        login_page.login("standard_user", "secret_sauce")

        sort_select = Select(driver.find_element(By.CSS_SELECTOR, ".product_sort_container"))
        sort_select.select_by_value("za")

        item_elements = driver.find_elements(By.CSS_SELECTOR, ".inventory_item_name")
        product_names = [item.text for item in item_elements]

        sorted_names = sorted(product_names, reverse=True)
        assert product_names == sorted_names, f"Danh sách không sắp xếp Z-A. Thực tế: {product_names}"

    @allure.story("Sort Products Price High to Low")
    def test_sort_products_high_to_low(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)

        login_page.open()
        login_page.login("standard_user", "secret_sauce")

        sort_select = Select(driver.find_element(By.CSS_SELECTOR, ".product_sort_container"))
        sort_select.select_by_value("hilo")

        price_elements = driver.find_elements(By.CSS_SELECTOR, ".inventory_item_price")
        prices = [float(price.text.replace("$", "")) for price in price_elements]

        sorted_prices = sorted(prices, reverse=True)
        assert prices == sorted_prices, f"Danh sách giá không sắp xếp giảm dần. Thực tế: {prices}"

    @allure.story("Add Multiple Products and Remove")
    def test_add_multiple_products_and_remove(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)

        login_page.open()
        login_page.login("standard_user", "secret_sauce")

        base_page.click_element((By.ID, "add-to-cart-sauce-labs-backpack"))
        base_page.click_element((By.ID, "add-to-cart-sauce-labs-bike-light"))

        badge_text = base_page.get_text((By.CSS_SELECTOR, ".shopping_cart_badge"))
        assert badge_text == "2", f"Giỏ hàng phải hiển thị 2 sản phẩm, thực tế là: {badge_text}"

        base_page.click_element((By.ID, "remove-sauce-labs-backpack"))

        badge_text_after = base_page.get_text((By.CSS_SELECTOR, ".shopping_cart_badge"))
        assert badge_text_after == "1", f"Giỏ hàng phải còn 1 sản phẩm sau khi xóa, thực tế là: {badge_text_after}"

    @allure.story("Product Detail View")
    def test_product_detail_view(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)

        login_page.open()
        login_page.login("standard_user", "secret_sauce")

        product_name_element = driver.find_element(By.CSS_SELECTOR, ".inventory_item_name")
        expected_product_name = product_name_element.text
        product_name_element.click()

        assert "/inventory-item.html" in driver.current_url, f"URL không đúng trang chi tiết: {driver.current_url}"

        detail_name = driver.find_element(By.CSS_SELECTOR, ".inventory_details_name").text
        detail_price = driver.find_element(By.CSS_SELECTOR, ".inventory_details_price").text

        assert detail_name == expected_product_name, f"Tên sản phẩm không khớp. Thực tế: {detail_name}"
        assert detail_price == "$29.99", f"Giá sản phẩm không khớp. Thực tế: {detail_price}"
