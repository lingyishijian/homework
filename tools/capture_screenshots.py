"""用 Playwright 驱动本机 Chrome，给实验报告抓运行截图。

用法（先启动开发服务器 http://127.0.0.1:5000）：
    .venv\\Scripts\\python.exe tools\\capture_screenshots.py
"""

import os
import sys

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5000"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "screenshots")
os.makedirs(OUT, exist_ok=True)

shots = []
errors = []


def shot(page, name, full=True, delay=700):
    page.wait_for_timeout(delay)
    path = os.path.join(OUT, name)
    page.screenshot(path=path, full_page=full)
    shots.append(path)
    print("shot:", name)


def login(page, username, password):
    page.goto(f"{BASE}/login")
    page.fill("#username", username)
    page.fill("#password", password)
    page.click("#submit")
    page.wait_for_load_state("networkidle")


def set_theme(page, mode):
    page.evaluate(
        """(m) => { localStorage.setItem('theme', m);
                    document.documentElement.setAttribute('data-theme', m);
                    document.dispatchEvent(new CustomEvent('themechange', {detail: m})); }""",
        mode,
    )


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    ctx = browser.new_context(viewport={"width": 1320, "height": 900}, device_scale_factor=1.5)
    page = ctx.new_page()
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))

    # 未登录跳转 + 登录页
    page.goto(f"{BASE}/donor/")
    page.wait_for_url("**/login*")
    shot(page, "01-login.png", full=False)

    login(page, "admin", "admin123")
    shot(page, "02-dashboard.png")

    page.goto(f"{BASE}/donor/")
    shot(page, "03-donor-list.png")

    page.goto(f"{BASE}/donor/?page=2")
    shot(page, "04-donor-list-page2.png")

    page.goto(f"{BASE}/donor/add")
    shot(page, "05-donor-add.png", full=False)
    page.click("#submit")
    page.wait_for_load_state("networkidle")
    shot(page, "06-form-validation.png", full=False)

    page.goto(f"{BASE}/donor/add")
    page.fill("#code", "D001")
    page.fill("#name", "重复编号测试")
    page.fill("#disease_type", "高血压")
    page.click("#submit")
    page.wait_for_load_state("networkidle")
    shot(page, "07-integrity-error.png", full=False)

    page.goto(f"{BASE}/donor/")
    page.click("table.table tbody tr td a")
    page.wait_for_load_state("networkidle")
    shot(page, "08-donor-detail.png")

    page.goto(f"{BASE}/sample/add")
    shot(page, "09-sample-form.png", full=False)

    page.goto(f"{BASE}/queries/q1?disease_type=2型糖尿病&gender=男")
    shot(page, "10-query1.png")
    page.goto(f"{BASE}/queries/q2?join_type=outer")
    shot(page, "11-query2-outer.png")
    page.goto(f"{BASE}/queries/q3")
    shot(page, "12-query3-group.png")
    page.goto(f"{BASE}/queries/q4?min_count=3")
    shot(page, "13-query4-having.png")
    page.goto(f"{BASE}/queries/q5?code=D001")
    shot(page, "14-query5-subquery.png")

    page.goto(f"{BASE}/queries/chart")
    page.wait_for_timeout(2500)
    shot(page, "15-chart.png")

    page.goto(f"{BASE}/queries/q1?disease_type=不存在的病")
    shot(page, "16-empty-state.png", full=False)

    page.goto(f"{BASE}/users")
    shot(page, "17-users.png")

    page.goto(f"{BASE}/no-such-page")
    shot(page, "18-404.png", full=False)

    # 数据看板 + 深色模式
    page.goto(f"{BASE}/stats")
    page.wait_for_timeout(2500)
    shot(page, "22-stats.png")
    set_theme(page, "dark")
    page.wait_for_timeout(1400)
    shot(page, "23-dark-stats.png")
    page.goto(f"{BASE}/")
    page.wait_for_timeout(800)
    shot(page, "24-dark-dashboard.png")
    set_theme(page, "light")

    # 全局搜索
    page.goto(f"{BASE}/donor/?q=D00")
    shot(page, "25-search.png")

    ctx.close()

    # 访客与录入员视角
    ctx2 = browser.new_context(viewport={"width": 1320, "height": 900}, device_scale_factor=1.5)
    page2 = ctx2.new_page()
    login(page2, "viewer", "viewer123")
    page2.goto(f"{BASE}/donor/")
    shot(page2, "19-viewer-list.png")
    page2.goto(f"{BASE}/donor/add")
    shot(page2, "20-403.png", full=False)
    ctx2.close()

    ctx3 = browser.new_context(viewport={"width": 1320, "height": 900}, device_scale_factor=1.5)
    page3 = ctx3.new_page()
    login(page3, "technician", "tech123")
    page3.goto(f"{BASE}/donor/")
    shot(page3, "21-technician-list.png")
    ctx3.close()

    browser.close()

# 压缩截图里的空白带，报告插图更紧凑
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trim_screenshots import squash  # noqa: E402

for name in sorted(os.listdir(OUT)):
    if name.endswith(".png"):
        squash(os.path.join(OUT, name))

print("total shots:", len(shots))
if errors:
    print("console errors:")
    for e in errors:
        print(" -", e[:160])
