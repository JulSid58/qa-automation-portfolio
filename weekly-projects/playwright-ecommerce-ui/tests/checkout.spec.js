import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/login.page.js';
import { InventoryPage } from '../pages/inventory.page.js';
import { CheckoutPage } from '../pages/checkout.page.js';

test.describe('Checkout', () => {
  test.beforeEach(async ({ page }) => {
    const loginPage = new LoginPage(page);
    const inventoryPage = new InventoryPage(page);

    await loginPage.open();
    await loginPage.login('standard_user', 'secret_sauce');
    await expect(page).toHaveURL(/inventory\.html/);

    await inventoryPage.addFirstItemToCart();
    await inventoryPage.openCart();
    await expect(page.getByTestId('cart-list')).toContainText('Sauce Labs Backpack');
  });

  test('user can complete checkout', async ({ page }) => {
    const checkoutPage = new CheckoutPage(page);

    await checkoutPage.start();
    await expect(page).toHaveURL(/checkout-step-one\.html/);

    await checkoutPage.fillCustomerInformation({
      firstName: 'Julia',
      lastName: 'Tester',
      postalCode: '12345'
    });
    await checkoutPage.continue();

    await expect(page).toHaveURL(/checkout-step-two\.html/);
    await expect(page.getByTestId('cart-list')).toContainText('Sauce Labs Backpack');

    await checkoutPage.finish();

    await expect(page).toHaveURL(/checkout-complete\.html/);
    await expect(checkoutPage.completeHeader).toHaveText('Thank you for your order!');
  });

  test('checkout requires customer first name', async ({ page }) => {
    const checkoutPage = new CheckoutPage(page);

    await checkoutPage.start();
    await checkoutPage.fillCustomerInformation({
      firstName: '',
      lastName: 'Tester',
      postalCode: '12345'
    });
    await checkoutPage.continue();

    await expect(checkoutPage.errorMessage).toBeVisible();
    await expect(checkoutPage.errorMessage).toContainText('First Name is required');
    await expect(page).toHaveURL(/checkout-step-one\.html/);
  });
});
