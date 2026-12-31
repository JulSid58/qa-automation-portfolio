import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/login.page.js';
import { InventoryPage } from '../pages/inventory.page.js';
import { CheckoutPage } from '../pages/checkout.page.js';

const BACKPACK = 'Sauce Labs Backpack';
const BIKE_LIGHT = 'Sauce Labs Bike Light';
const CUSTOMER = {
  firstName: 'Demo',
  lastName: 'Tester',
  postalCode: '12345'
};

// Use integer cents; avoid floating-point rounding errors when comparing money.
function cents(text) {
  const match = text.match(/\$(\d+)\.(\d{2})\s*$/);
  if (!match) {
    throw new Error(`Expected a dollar amount with two decimals, received: ${text}`);
  }
  return Number(match[1]) * 100 + Number(match[2]);
}

test.describe('Checkout', () => {
  test.beforeEach(async ({ page }) => {
    const loginPage = new LoginPage(page);
    const inventoryPage = new InventoryPage(page);

    await loginPage.open();
    await loginPage.login('standard_user', 'secret_sauce');
    await expect(page).toHaveURL(/inventory\.html/);

    await inventoryPage.addProductToCart(BACKPACK);
    await inventoryPage.addProductToCart(BIKE_LIGHT);
    await inventoryPage.openCart();
    await expect(page.getByTestId('cart-list').getByTestId('inventory-item-name')).toHaveCount(2);
  });

  test('user can complete checkout with consistent item prices and totals', async ({ page }) => {
    const checkoutPage = new CheckoutPage(page);

    await checkoutPage.start();
    await expect(page).toHaveURL(/checkout-step-one\.html/);
    await checkoutPage.fillCustomerInformation(CUSTOMER);
    await checkoutPage.continue();

    await expect(page).toHaveURL(/checkout-step-two\.html/);
    const productNames = page.getByTestId('cart-list').getByTestId('inventory-item-name');
    await expect(productNames).toHaveCount(2);
    await expect(productNames.filter({ hasText: BACKPACK })).toBeVisible();
    await expect(productNames.filter({ hasText: BIKE_LIGHT })).toBeVisible();

    await expect(checkoutPage.itemPrices).toHaveCount(2);
    await expect(checkoutPage.subtotalLabel).toBeVisible();
    await expect(checkoutPage.taxLabel).toBeVisible();
    await expect(checkoutPage.totalLabel).toBeVisible();

    const sumOfItemPrices = (await checkoutPage.itemPrices.allTextContents())
      .map(cents)
      .reduce((sum, price) => sum + price, 0);
    const subtotal = cents(await checkoutPage.subtotalLabel.innerText());
    const tax = cents(await checkoutPage.taxLabel.innerText());
    const total = cents(await checkoutPage.totalLabel.innerText());

    expect(subtotal, 'subtotal must equal the sum of item prices').toBe(sumOfItemPrices);
    expect(total, 'total must equal subtotal plus displayed tax').toBe(subtotal + tax);

    await checkoutPage.finish();

    await expect(page).toHaveURL(/checkout-complete\.html/);
    await expect(checkoutPage.completeHeader).toHaveText('Thank you for your order!');
    await expect(page.getByTestId('shopping-cart-badge')).toHaveCount(0);
  });

  const requiredFields = [
    { field: 'firstName', label: 'First Name' },
    { field: 'lastName', label: 'Last Name' },
    { field: 'postalCode', label: 'Postal Code' }
  ];

  for (const { field, label } of requiredFields) {
    test(`checkout requires customer ${label.toLowerCase()}`, async ({ page }) => {
      const checkoutPage = new CheckoutPage(page);

      await checkoutPage.start();
      await checkoutPage.fillCustomerInformation({ ...CUSTOMER, [field]: '' });
      await checkoutPage.continue();

      await expect(checkoutPage.errorMessage).toBeVisible();
      await expect(checkoutPage.errorMessage).toContainText(`${label} is required`);
      await expect(page).toHaveURL(/checkout-step-one\.html/);

      // Enter the missing field and verify the same checkout can continue.
      await checkoutPage.fillCustomerInformation(CUSTOMER);
      await checkoutPage.continue();
      await expect(page).toHaveURL(/checkout-step-two\.html/);
    });
  }
});
