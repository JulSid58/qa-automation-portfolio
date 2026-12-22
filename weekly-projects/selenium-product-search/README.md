# Selenium Product Search UI Tests

A small Python + Selenium + pytest project that checks product search on the public demo website [Automation Exercise](https://automationexercise.com).

## What is covered

- Open the Products page.
- Search for a product by name.
- Wait until the search results page is displayed.
- Check that the page heading is `SEARCHED PRODUCTS`.
- Check that the product `Blue Top` is present in the results.

## Tools and approach

- Python
- Selenium WebDriver
- pytest fixtures
- Page Object Model
- Explicit waits with `WebDriverWait` and expected conditions

Page locators and actions are kept in `pages/products.py`. The test contains the user flow and assertions.

## Requirements

- Python 3.10+
- Google Chrome
- Internet access to open the demo website

Selenium Manager normally handles the matching browser driver automatically when the test starts.

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the test

From this project directory:

```bash
python -m pytest tests/test_search_blue_top.py -v
```

To specify the base URL:

```bash
UI_BASE_URL=https://automationexercise.com python -m pytest tests/test_search_blue_top.py -v
```

## Notes

This is an independent portfolio exercise based on Selenium and pytest concepts practised in a learning project. It is kept separate from the instructor-led `aqa_tests_starter` repository.

The test depends on the availability and current structure of the public demo website. If its markup changes, the locators may need to be updated.
