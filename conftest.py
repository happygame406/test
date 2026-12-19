import csv
import json
import time
from datetime import datetime

import allure
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

import config


@pytest.fixture(params=config.BROWSERS)
def driver(request):
    """Фикстура получения и удаления драйвера. Implicit wait = 0."""
    browser = request.param

    if browser == "chrome":
        opts = ChromeOptions()
        if config.HEADLESS:
            opts.add_argument("--headless=new")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--window-size=1920,1080")
        opts.set_capability("goog:loggingPrefs", {"performance": "ALL", "browser": "ALL"})
        d = webdriver.Chrome(options=opts)
    else:
        opts = FirefoxOptions()
        if config.HEADLESS:
            opts.add_argument("-headless")
        d = webdriver.Firefox(options=opts)

    d.implicitly_wait(0)
    d.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
    yield d
    d.quit()


@pytest.fixture(scope="session")
def base_url():
    """Фикстура получения URL из конфига."""
    return config.BASE_URL

_metrics = []


def record_metric(name: str, value_ms: float, browser: str = "", test_name: str = ""):
    entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "metric": name,
        "value_ms": round(value_ms, 2),
        "browser": browser,
        "test": test_name,
    }
    _metrics.append(entry)
    allure.attach(
        f"{name}: {entry['value_ms']} ms",
        name=f"metric_{name}",
        attachment_type=allure.attachment_type.TEXT,
    )


def save_metrics():
    if not _metrics:
        return

    with open(config.METRICS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["timestamp", "metric", "value_ms", "browser", "test"]
        )
        writer.writeheader()
        writer.writerows(_metrics)

    with open(config.METRICS_JSON, "w", encoding="utf-8") as f:
        json.dump(_metrics, f, ensure_ascii=False, indent=2)

    allure.attach.file(
        config.METRICS_CSV, name="metrics.csv", attachment_type=allure.attachment_type.CSV
    )
    allure.attach.file(
        config.METRICS_JSON, name="metrics.json", attachment_type=allure.attachment_type.JSON
    )


@pytest.fixture(scope="session", autouse=True)
def metrics_saver():
    yield
    save_metrics()

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item):
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call" and rep.failed:
        driver = item.funcargs.get("driver")
        if not driver:
            return

        allure.attach(
            driver.get_screenshot_as_png(),
            name="failure_screenshot",
            attachment_type=allure.attachment_type.PNG,
        )

        try:
            logs = driver.get_log("browser")
            allure.attach(
                str(logs), name="browser_logs", attachment_type=allure.attachment_type.TEXT
            )
        except Exception:
            allure.attach(
                "Browser logs unavailable",
                name="browser_logs",
                attachment_type=allure.attachment_type.TEXT,
            )

        try:
            if driver.capabilities.get("browserName", "").lower() == "chrome":
                net_logs = driver.get_log("performance")
                net_lines = []
                for entry in net_logs:
                    msg = json.loads(entry["message"])["message"]
                    if msg.get("method") == "Network.responseReceived":
                        url = msg["params"]["response"]["url"]
                        status = msg["params"]["response"]["status"]
                        net_lines.append(f"{status} {url}")
                allure.attach(
                    "\n".join(net_lines[-100:]),
                    name="network_requests",
                    attachment_type=allure.attachment_type.TEXT,
                )
            else:
                allure.attach(
                    "Network logs unavailable for this browser",
                    name="network_requests",
                    attachment_type=allure.attachment_type.TEXT,
                )
        except Exception as e:
            allure.attach(
                f"Network logs error: {e}",
                name="network_requests",
                attachment_type=allure.attachment_type.TEXT,
            )