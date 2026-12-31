# Mobile QA Automation Lab | Android + Appium

A self-contained **native Android** mini shop and a small Python/Appium test framework. The app is a synthetic target created for this portfolio: it never connects to a backend, asks for real credentials, or makes payments. A reviewer can build the APK from the included source instead of downloading an untrusted third-party binary.

## What this demonstrates

- UiAutomator2, explicit waits, stable native resource IDs, Page Objects and pytest fixtures.
- Positive and negative login, input validation, state transitions, cart arithmetic, empty-cart guard, checkout, and order confirmation.
- A clean application session for each test, synthetic test data, and failure diagnostics (screenshot, UI hierarchy and logcat).
- Separate verification of host-only framework contracts and **actual** Android device coverage. Host checks are not UI test results.

## Structure

| Path | Purpose |
| --- | --- |
| `demo-app/` | Minimal Android Java training app, built with Gradle |
| `pages/shop.py` | Page Objects and wait helpers |
| `config.py` | Local server, device and APK configuration |
| `conftest.py` | Session lifecycle, opt-in test selection, evidence capture |
| `tests/test_framework_contract.py` | Host-only contracts for capabilities, locators, orchestration and diagnostics |
| `tests/test_shop_mobile.py` | Eight Android UI cases (including three parameterized negative-login cases) |
| `artifacts/` | Generated JUnit XML, Appium/server logs, screenshots and UI hierarchy on failure; not committed |

## Run host checks (no emulator required)

Python 3.11 or 3.12 recommended. In the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -m "not mobile" -v --junitxml=artifacts/host-junit.xml
```

Dependencies are pinned; the suite does not need network access after installation. Running plain pytest deliberately skips mobile cases unless the `--mobile` flag is passed. 

## Run the actual Android suite

1. Install a JDK 17, Node.js 20+, [Android Studio](https://developer.android.com/studio) and the Android SDK (platform 34, build tools 34.0.0, platform-tools, emulator and an Android API 34 system image).
2. Install Gradle 8.7 (e.g. using [Gradle distributions](https://gradle.org/releases/)). Export the Android SDK path as `ANDROID_HOME` and make `adb` accessible.
3. Configure an Android Virtual Device at API 34: use arm64-v8a on Apple Silicon and x86_64 on Intel/Linux. Start the device, ensure `adb devices` reports the desired device as `device`, and select its serial explicitly.
4. Build the included application and start Appium locally:

```bash
# from weekly-projects/mobile-qa-appium
gradle -p demo-app assembleDebug
npm install -g appium@2.19.0
appium driver install uiautomator2@4.2.9
appium driver doctor uiautomator2
mkdir -p artifacts
appium --address 127.0.0.1 --port 4723 --log artifacts/appium.log
```

In a second terminal, activate the same Python virtual environment and run:

```bash
adb devices
# Substitute the serial shown by adb devices
export MOBILE_UDID=emulator-5554
# Optional overrides: APPIUM_SERVER_URL and MOBILE_APK
python -m pytest --mobile -m mobile -v --junitxml=artifacts/mobile-junit.xml
```

Use the designated local test emulator or a dedicated authorized test device; this suite is not designed for personal devices, production apps, or real accounts. The demo login is `demo_user` / `demo_pass` and shipping inputs are fictional.

## Test coverage

| Scenario | Expected outcome |
| --- | --- |
| Valid login + logout | Product screen then sign-in; empty cart on login |
| Incorrect password | User remains on sign-in and receives an error |
| Missing username | Required-field error |
| Missing password | Required-field error |
| Empty cart | Total $0.00; checkout disabled |
| Add, quantity, remove | Correct count, $47.48 for 2 shirts + mug, then $27.49 and finally $0.00 |
| Checkout validation + confirmation | Required-field errors; synthetic checkout confirms $7.50; cart is cleared |
| Navigate between cart and product list | Selected quantity persists while navigating |

## CI and evidence

The [Mobile QA Lab workflow](../../.github/workflows/mobile-qa-appium.yml) runs host checks and builds the APK when this project changes. The emulator job is opt-in using **Run workflow > Run Android emulator tests** so normal pull requests do not require device provisioning. It launches an API 34 emulator, starts Appium, runs the explicitly selected mobile tests and uploads reports/logs.

**Verification scope:** See CI status and its artifacts. The host contract tests exercise actual Python/Appium configuration and mocked page/evidence paths, not a running app. Android build and device run require an SDK/AVD; only claim a device test result when the emulator job's JUnit report exists. No commercial automation experience or production quality claims are implied.

## Limitations

The shop is intentionally small: single activity, in-memory cart state, no API/database, no actual authentication, payments, persistence across process death, or iOS coverage. This is a practical entry-point for mobile UI automation, not a production e-commerce application.
