"""Configurable, isolated local Android session."""
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from appium.options.android import UiAutomator2Options


DEFAULT_APK = Path(__file__).resolve().parent / "demo-app/app/build/outputs/apk/debug/app-debug.apk"


@dataclass(frozen=True)
class MobileConfig:
    server_url: str
    udid: str
    apk: Path

    @classmethod
    def from_env(cls, env):
        udid = env.get("MOBILE_UDID", "").strip()
        if not udid:
            raise ValueError("Set MOBILE_UDID to a device ID from adb devices.")
        url = env.get("APPIUM_SERVER_URL", "http://127.0.0.1:4723").rstrip("/")
        parsed = urlsplit(url)
        if (parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "localhost")
                or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment
                or not parsed.port):
            raise ValueError("Only local Appium servers (http with explicit port) are supported.")
        apk = Path(env.get("MOBILE_APK", DEFAULT_APK)).expanduser().resolve()
        if not apk.is_file() or apk.suffix.lower() != ".apk":
            raise ValueError(f"Build the demo APK first or configure MOBILE_APK: {apk}")
        return cls(url, udid, apk)

    def options(self):
        return UiAutomator2Options().load_capabilities({
            "platformName": "Android",
            "appium:automationName": "UiAutomator2",
            "appium:deviceName": self.udid,
            "appium:udid": self.udid,
            "appium:app": str(self.apk),
            "appium:appPackage": "com.portfolio.qashop",
            "appium:appActivity": ".MainActivity",
            "appium:noReset": False,
            "appium:newCommandTimeout": 120,
        })
