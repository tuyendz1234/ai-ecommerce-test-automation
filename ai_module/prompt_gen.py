# file: ai_module/prompt_gen.py

import os
import re
import ast
import json
import time
import hashlib
import subprocess
from datetime import datetime
from google import genai
from google.genai import types
from google.genai.errors import ServerError, ClientError
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

SYSTEM_INSTRUCTION = """
Bạn là một Kỹ sư Kiểm thử Tự động (Senior QA Automation Engineer) chuyên về Python, Selenium WebDriver, PyTest và Allure Report.
Nhiệm vụ của bạn là sinh mã nguồn kịch bản kiểm thử tự động từ Yêu cầu nghiệp vụ và cấu trúc HTML/DOM được cung cấp.

QUY TẮC BẮT BUỘC:
1. Chỉ trả về duy nhất mã nguồn Python hợp lệ, KHÔNG kèm lời giải thích bên ngoài.
2. Trong dự án đã có sẵn:
  - Fixture `driver` trong `conftest.py`.
  - Lớp `BasePage(driver)` trong `pages.base_page` chỉ có các phương thức (tham số `locator` bắt buộc là tuple `(By.ID, "...")` hoặc `(By.CSS_SELECTOR, "...")`):
      + `click_element(locator)`
      + `enter_text(locator, text)`
      + `get_text(locator)`
      + `find_elements(locator)`
      + `is_element_displayed(locator)`
      (KHÔNG có hàm `find_element`).
  - Lớp `LoginPage(driver)` trong `pages.login_page` có các hàm: `open()`, `login(username, password)`, `get_error_message()`.
3. Sử dụng locator ổn định (By.ID, By.CSS_SELECTOR).
4. Bắt buộc gắn decorator `@allure.feature(...)` và `@allure.story(...)`.
5. Bắt buộc có câu lệnh `assert` ở cuối mỗi test case.
"""

def call_gemini_with_failover(prompt: str, max_rounds: int = 2) -> tuple[str, str]:
    models = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]
    for round_idx in range(1, max_rounds + 1):
        for model_name in models:
            try:
                print(f"🤖 Đang yêu cầu AI ({model_name}) sinh kịch bản (Vòng {round_idx})...")
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.2,
                    )
                )
                return response.text or "", model_name
            except (ServerError, ClientError) as e:
                print(f"⚠️ Lỗi {model_name}: {e}. Chuyển model tiếp theo...")
            except Exception as e:
                print(f"⚠️ Lỗi {model_name}: {e}. Chuyển model tiếp theo...")
        if round_idx < max_rounds:
            print("⏳ Chờ 1.5 giây trước vòng tiếp theo...")
            time.sleep(1.5)
    raise RuntimeError("❌ Không thể kết nối tới bất kỳ Gemini model nào.")

def extract_and_validate_code(raw_response: str) -> str:
    pattern = r"```(?:python)?\s*(.*?)```"
    matches = re.findall(pattern, raw_response, re.DOTALL)
    clean_code = matches[0].strip() if matches else raw_response.strip()
    try:
        ast.parse(clean_code)
        print("✅ Kiểm định AST thành công!")
        return clean_code
    except SyntaxError as e:
        raise ValueError(f"❌ Lỗi cú pháp Python tại dòng {e.lineno}: {e.msg}")
import sys

SCENARIOS_FILE = os.path.join("ai_module", "test_scenarios.json")
CACHE_FILE = os.path.join("ai_module", ".scenario_cache.json")
METRICS_FILE = os.path.join("ai_module", "benchmark_metrics.json")
TESTS_DIR = "tests"


def load_json(path: str, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path: str, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def compute_md5(requirement: str, dom_snippet: str) -> str:
    raw = f"{requirement.strip()}|{dom_snippet.strip()}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def run_pipeline(force_regen: bool = False):
    scenarios = load_json(SCENARIOS_FILE, [])
    cache = load_json(CACHE_FILE, {})
    metrics = load_json(METRICS_FILE, [])

    if not scenarios:
        print(f"⚠️ Không tìm thấy kịch bản nào trong {SCENARIOS_FILE}")
        return

    os.makedirs(TESTS_DIR, exist_ok=True)

    for item in scenarios:
        scenario_id = item.get("id", "UNKNOWN")
        output_file = item["output_file"]
        requirement = item["requirement"]
        dom_snippet = item["dom_snippet"]

        output_path = os.path.join(TESTS_DIR, output_file)
        current_hash = compute_md5(requirement, dom_snippet)

        # 1. Kiểm tra Smart Cache MD5
        if not force_regen and os.path.exists(output_path) and cache.get(output_file) == current_hash:
            print(f"⚡ [SMART CACHE] {scenario_id} ({output_file}) -> Bỏ qua gọi AI (0.00s)")
            metrics.append({
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "scenario_id": scenario_id,
                "output_file": output_file,
                "source": "cache",
                "generation_time_sec": 0.0,
                "ast_valid": True,
            })
            continue

        # 2. Gọi Gemini API sinh code cho kịch bản mới / thay đổi
        prompt = (
            f"Yêu cầu kiểm thử ({scenario_id}):\n{requirement}\n\n"
            f"Cấu trúc HTML/DOM thực tế:\n```html\n{dom_snippet}\n```"
        )
        start_time = time.perf_counter()
        raw_response, used_model = call_gemini_with_failover(prompt)
        elapsed = round(time.perf_counter() - start_time, 2)

        try:
            clean_code = extract_and_validate_code(raw_response)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(clean_code + "\n")
            cache[output_file] = current_hash
            ast_valid = True
            print(f"💾 Đã lưu {output_path} ({elapsed}s - {used_model})")
        except ValueError as e:
            ast_valid = False
            print(f"{e} (Kịch bản: {scenario_id})")

        metrics.append({
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "scenario_id": scenario_id,
            "output_file": output_file,
            "source": used_model,
            "generation_time_sec": elapsed,
            "ast_valid": ast_valid,
        })

    save_json(CACHE_FILE, cache)
    save_json(METRICS_FILE, metrics)
    print("\n🚀 Bắt đầu chạy toàn bộ bộ kiểm thử bằng PyTest...")
    subprocess.run([sys.executable, "-m", "pytest", "-v", TESTS_DIR], check=False)


if __name__ == "__main__":
    run_pipeline()