export class CartPage {
  constructor(page) {
    this.page = page;
    this.cartList = page.getByTestId('cart-list');
    this.productNames = this.cartList.getByTestId('inventory-item-name');
    this.cartBadge = page.getByTestId('shopping-cart-badge');
  }

  product(name) {
    return this.cartList.getByTestId('inventory-item').filter({
      has: this.page.getByText(name, { exact: true })
    });
  }

  async removeProduct(name) {
    await this.product(name).getByRole('button', { name: 'Remove' }).click();
  }
}
