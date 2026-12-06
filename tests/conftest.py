# file: tests/conftest.py

import time
import os
import pytest
import allure
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


def phan_tich_nguyen_nhan_loi(error_text: str, current_url: str) -> str:
    """Phân loại lỗi Selenium/PyTest và giải thích lý do, nguyên nhân bằng tiếng Việt."""
    if "TimeoutException" in error_text or "Không tìm thấy phần tử" in error_text:
        ly_do = "Hết thời gian chờ (Timeout) nhưng phần tử không xuất hiện."
        nguyen_nhan = "Sai locator (ID/CSS), trang web tải chậm, hoặc trình duyệt bị chuyển hướng sang trang khác."
    elif "AssertionError" in error_text:
        ly_do = "Kết quả thực tế trên web không khớp với kết quả mong đợi (Assert failed)."
        nguyen_nhan = "Lỗi nghiệp vụ (bug) của trang web, dữ liệu thay đổi, hoặc câu lệnh kiểm chứng bị sai."
    elif "ElementClickInterceptedException" in error_text:
        ly_do = "Không thể click vào nút bấm vì bị phần tử khác che khuất."
        nguyen_nhan = "Có popup quảng cáo, banner cookie hoặc thanh menu nổi đang đè lên phần tử."
    elif "StaleElementReferenceException" in error_text:
        ly_do = "Phần tử đã bị làm mới hoặc xóa khỏi DOM sau khi tìm thấy."
        nguyen_nhan = "Trang web vừa reload/cập nhật giao diện ngay giữa lúc Selenium đang thao tác."
    elif "NoSuchElementException" in error_text:
        ly_do = "Không tồn tại phần tử khớp với locator trên trang hiện tại."
        nguyen_nhan = "Cấu trúc HTML của trang đã thay đổi hoặc chưa chờ trang tải xong."
    else:
        ly_do = "Lỗi ngoại lệ hệ thống hoặc lỗi thực thi kịch bản."
        nguyen_nhan = "Xem chi tiết dòng traceback bên dưới để xác định chính xác dòng code gây lỗi."

    return (
        f"🚨 PHÂN TÍCH LỖI TỰ ĐỘNG\n"
        f"- URL tại thời điểm lỗi: {current_url}\n"
        f"- Lý do: {ly_do}\n"
        f"- Nguyên nhân khả dĩ: {nguyen_nhan}\n"
        f"- Chi tiết kỹ thuật:\n{error_text}"
    )


@pytest.fixture(scope="function")
def driver(request):
    """Khởi tạo Chrome, tự động chụp ảnh và phân tích nguyên nhân nếu test case bị Fail."""
    chrome_options = Options()
    chrome_options.add_argument("--incognito")
    chrome_options.add_argument("--guest")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--disable-popup-blocking")
    chrome_options.page_load_strategy = "eager"  # Chỉ chờ DOM sẵn sàng, bỏ qua quảng cáo treo


    # Hỗ trợ chế độ CI/CD
    if os.getenv("CI") == "true":
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=chrome_options)
    driver.set_page_load_timeout(30)
    driver.implicitly_wait(5)

    yield driver  # Trả driver cho bài test thực thi

    # Kiểm tra xem bài test vừa chạy có bị lỗi (Fail) không
    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        try:
            # 1. Chụp ảnh màn hình đính kèm vào Allure
            screenshot = driver.get_screenshot_as_png()
            allure.attach(
                screenshot,
                name=f"Screenshot_Loi_{request.node.name}",
                attachment_type=allure.attachment_type.PNG
            )
            print(f"\n📸 Đã tự động chụp ảnh lỗi cho bài test: {request.node.name}")

            # 2. Phân tích lý do & nguyên nhân lỗi -> In ra Terminal + Đính kèm Allure
            error_detail = str(request.node.rep_call.longrepr)
            diagnosis = phan_tich_nguyen_nhan_loi(error_detail, driver.current_url)
            print(f"\n{diagnosis}\n")
            allure.attach(
                diagnosis,
                name=f"Phan_Tich_Loi_{request.node.name}",
                attachment_type=allure.attachment_type.TEXT
            )
        except Exception as e:
            print(f"\nKhông thể chụp ảnh hoặc phân tích lỗi: {e}")

    # Giữ trình duyệt mở thêm vài giây ở cuối bài test (nếu bật END_DELAY)
    end_delay = float(os.getenv("END_DELAY", "0"))
    if end_delay > 0:
        time.sleep(end_delay)

    driver.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook nội bộ của PyTest để ghi nhận trạng thái kết quả của từng phase."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)