export class InventoryPage {
  constructor(page) {
    this.page = page;
    this.title = page.getByTestId('title');
    this.inventoryItems = page.getByTestId('inventory-item');
    this.cartLink = page.getByTestId('shopping-cart-link');
    this.cartBadge = page.getByTestId('shopping-cart-badge');
  }

  product(name) {
    return this.inventoryItems.filter({
      has: this.page.getByText(name, { exact: true })
    });
  }

  async addProductToCart(name) {
    await this.product(name).getByRole('button', { name: 'Add to cart' }).click();
  }

  async removeProductFromCart(name) {
    await this.product(name).getByRole('button', { name: 'Remove' }).click();
  }

  async openCart() {
    await this.cartLink.click();
  }
}
