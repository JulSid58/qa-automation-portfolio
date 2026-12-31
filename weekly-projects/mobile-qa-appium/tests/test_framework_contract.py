"""Host-only contract tests; no emulator or network needed after dependency install."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import Mock

import pytest

from config import MobileConfig
from conftest import capture_evidence
from pages.shop import LoginPage, locator


ROOT = Path(__file__).resolve().parents[1]


def test_capabilities_are_w3c_and_target_the_demo(tmp_path):
    apk = tmp_path / "demo.apk"
    apk.touch()
    config = MobileConfig.from_env({"MOBILE_APK": str(apk), "MOBILE_UDID": "emulator-5554"})
    caps = config.options().to_capabilities()
    assert caps["platformName"] == "Android"
    assert caps["appium:app"] == str(apk)
    assert caps["appium:udid"] == "emulator-5554"
    assert caps["appium:automationName"] == "UiAutomator2"
    assert caps["appium:appPackage"] == "com.portfolio.qashop"
    assert caps["appium:noReset"] is False
    assert config.server_url == "http://127.0.0.1:4723"


@pytest.mark.parametrize("env,match", [
    ({}, "MOBILE_UDID"),
    ({"MOBILE_UDID": "demo", "MOBILE_APK": "/missing.apk"}, "Build the demo APK"),
    ({"MOBILE_UDID": "demo", "APPIUM_SERVER_URL": "https://example.invalid"}, "Only local"),
])
def test_configuration_rejects_invalid_inputs(env, match):
    with pytest.raises(ValueError, match=match):
        MobileConfig.from_env(env)


def test_locator_contract_matches_declared_android_ids():
    ids = {
        item.attrib["name"]
        for item in ET.parse(ROOT / "demo-app/app/src/main/res/values/ids.xml").getroot()
    }
    java = (ROOT / "demo-app/app/src/main/java/com/portfolio/qashop/MainActivity.java").read_text()
    page_source = (ROOT / "pages/shop.py").read_text()
    statics = set(re.findall(r'(?:visible|text|tap|enter)\("([a-z_]+)"', page_source))
    expanded = {"add_tshirt", "add_mug", "remove_tshirt", "remove_mug", "tshirt_quantity", "mug_quantity"}
    assert statics | expanded <= ids
    assert ids <= set(re.findall(r'R\.id\.([a-z_]+)', java))
    assert locator("login") == ("id", "com.portfolio.qashop:id/login")


def test_login_page_orchestrates_inputs_without_fixed_waits():
    page = LoginPage(Mock())
    page.enter = Mock()
    page.hide_keyboard = Mock()
    page.tap = Mock()
    page.login("demo_user", "demo_pass")
    assert page.enter.call_args_list[0].args == ("username", "demo_user")
    assert page.enter.call_args_list[1].args == ("password", "demo_pass")
    page.hide_keyboard.assert_called_once_with()
    page.tap.assert_called_once_with("login")


def test_capture_saves_xml_and_logs_even_if_screenshot_fails(tmp_path):
    driver = Mock()
    driver.save_screenshot.side_effect = RuntimeError("demo camera failure")
    driver.page_source = "<hierarchy/>"
    driver.get_log.return_value = [{"message": "demo"}]
    capture_evidence(driver, "tests/test_shop_mobile.py::test_login", tmp_path)
    xml = next(tmp_path.glob("*.xml"))
    assert xml.read_text() == "<hierarchy/>"
    assert json.loads(next(tmp_path.glob("*.logcat.json")).read_text()) == [{"message": "demo"}]
    errors = json.loads(next(tmp_path.glob("*.diagnostic_errors.json")).read_text())
    assert errors == {"png": "RuntimeError"}


def test_artifact_filename_is_safe(tmp_path):
    driver = Mock()
    driver.save_screenshot.return_value = False
    driver.page_source = "<hierarchy/>"
    driver.get_log.return_value = []
    capture_evidence(driver, "../../unsafe/name[argument]", tmp_path)
    assert len(list(tmp_path.iterdir())) == 3
    assert all("/" not in path.name and ":" not in path.name for path in tmp_path.iterdir())
