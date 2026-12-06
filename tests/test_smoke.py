from pages.base_page import BasePage

def test_google_search_smoke(driver):
    """
    Test case khói (Smoke Test):
    Kiểm tra Chrome có tự bật lên, truy cập trang web và lấy tiêu đề thành công không.
    """
    # 1. Khởi tạo BasePage với driver được truyền tự động từ conftest.py
    page = BasePage(driver)
    
    # 2. Điều hướng tới một trang web
    driver.get("https://www.google.com")
    
    # 3. PyTest kiểm tra phán quyết (Assertion)
    assert "Google" in driver.title
    print("\n✅ Hệ thống Automation Test hoạt động bình thường!")