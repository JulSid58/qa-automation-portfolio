import json
import os
import re
from pathlib import Path

import pytest
from appium import webdriver

from config import MobileConfig


def pytest_addoption(parser):
    parser.addoption("--mobile", action="store_true", help="Run live Android tests.")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--mobile"):
        return
    skip = pytest.mark.skip(reason="Use --mobile with the local emulator and Appium.")
    for item in items:
        if item.get_closest_marker("mobile"):
            item.add_marker(skip)


@pytest.fixture
def driver(request):
    config = MobileConfig.from_env(os.environ)
    session = webdriver.Remote(config.server_url, options=config.options())
    request.node.mobile_driver = session
    try:
        yield session
    finally:
        session.quit()


def capture_evidence(driver, nodeid, folder):
    """Collect diagnostics individually: a broken screenshot must not hide the real failure."""
    folder.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^a-zA-Z0-9_.-]", "_", nodeid)[-130:]
    failures = {}
    actions = {
        "png": lambda path: driver.save_screenshot(str(path)),
        "xml": lambda path: path.write_text(driver.page_source, encoding="utf-8"),
        "logcat.json": lambda path: path.write_text(json.dumps(driver.get_log("logcat"), indent=2), encoding="utf-8"),
    }
    for extension, action in actions.items():
        try:
            if action(folder / f"{stem}.{extension}") is False:
                failures[extension] = "not saved"
        except Exception as exc:
            failures[extension] = type(exc).__name__
    if failures:
        (folder / f"{stem}.diagnostic_errors.json").write_text(
            json.dumps(failures, indent=2), encoding="utf-8"
        )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    result = outcome.get_result()
    session = getattr(item, "mobile_driver", None)
    if result.when == "call" and result.failed and session is not None:
        try:
            capture_evidence(session, item.nodeid, Path("artifacts/failures"))
        except OSError:
            pass  # Do not mask the original assertion failure.
