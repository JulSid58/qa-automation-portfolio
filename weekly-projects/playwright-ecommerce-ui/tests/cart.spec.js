import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/login.page.js';
import { InventoryPage } from '../pages/inventory.page.js';
import { CartPage } from '../pages/cart.page.js';

const BACKPACK = 'Sauce Labs Backpack';
const BIKE_LIGHT = 'Sauce Labs Bike Light';

test.describe('Shopping cart', () => {
  test.beforeEach(async ({ page }) => {
    const loginPage = new LoginPage(page);
    await loginPage.open();
    await loginPage.login('standard_user', 'secret_sauce');
    await expect(page).toHaveURL(/inventory\.html/);
  });

  test('user can add a product to the cart', async ({ page }) => {
    const inventoryPage = new InventoryPage(page);
    const cartPage = new CartPage(page);

    await inventoryPage.addProductToCart(BACKPACK);
    await expect(inventoryPage.cartBadge).toHaveText('1');

    await inventoryPage.openCart();
    await expect(cartPage.productNames).toHaveText([BACKPACK]);
  });

  test('user can remove a product from the cart', async ({ page }) => {
    const inventoryPage = new InventoryPage(page);
    const cartPage = new CartPage(page);

    await inventoryPage.addProductToCart(BACKPACK);
    await expect(inventoryPage.cartBadge).toHaveText('1');

    await inventoryPage.removeProductFromCart(BACKPACK);
    await expect(inventoryPage.cartBadge).toHaveCount(0);
    await expect(inventoryPage.product(BACKPACK).getByRole('button', {
      name: 'Add to cart'
    })).toBeVisible();

    await inventoryPage.openCart();
    await expect(cartPage.productNames).toHaveCount(0);
  });

  test('cart persists after reload and removal keeps other products', async ({ page }) => {
    const inventoryPage = new InventoryPage(page);
    const cartPage = new CartPage(page);

    await inventoryPage.addProductToCart(BACKPACK);
    await inventoryPage.addProductToCart(BIKE_LIGHT);
    await expect(inventoryPage.cartBadge).toHaveText('2');
    await inventoryPage.openCart();

    await page.reload();
    await expect(cartPage.productNames).toHaveCount(2);
    await expect(cartPage.productNames.filter({ hasText: BACKPACK })).toBeVisible();
    await expect(cartPage.productNames.filter({ hasText: BIKE_LIGHT })).toBeVisible();
    await expect(cartPage.cartBadge).toHaveText('2');

    await cartPage.removeProduct(BACKPACK);
    await expect(cartPage.productNames).toHaveText([BIKE_LIGHT]);
    await expect(cartPage.cartBadge).toHaveText('1');
  });
});
