package com.portfolio.qashop;

import android.app.Activity;
import android.graphics.Typeface;
import android.os.Bundle;
import android.text.InputType;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.Locale;

/** A deliberately small, local training application. No network or real payments. */
public class MainActivity extends Activity {
    private static final int TSHIRT_CENTS = 1999;
    private static final int MUG_CENTS = 750;
    private int shirts = 0;
    private int mugs = 0;
    private LinearLayout content;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        showLogin();
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private void screen(String title) {
        ScrollView root = new ScrollView(this);
        root.setFillViewport(true);
        content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(20), dp(20), dp(20), dp(20));
        root.addView(content);
        setContentView(root);
        TextView heading = label(R.id.heading, title);
        heading.setTextSize(24);
        heading.setTypeface(null, Typeface.BOLD);
    }

    private TextView label(int id, String text) {
        TextView v = new TextView(this);
        if (id != 0) v.setId(id);
        v.setText(text);
        v.setTextSize(17);
        v.setPadding(0, dp(8), 0, dp(6));
        content.addView(v);
        return v;
    }

    private EditText field(int id, String hint, int inputType) {
        EditText v = new EditText(this);
        v.setId(id);
        v.setHint(hint);
        v.setInputType(inputType);
        v.setSingleLine(true);
        content.addView(v);
        return v;
    }

    private Button button(int id, String text, Runnable action) {
        Button v = new Button(this);
        v.setId(id);
        v.setText(text);
        v.setAllCaps(false);
        v.setOnClickListener(ignored -> action.run());
        content.addView(v);
        return v;
    }

    private void hideKeyboard() {
        View focused = getCurrentFocus();
        if (focused != null) {
            InputMethodManager manager = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
            manager.hideSoftInputFromWindow(focused.getWindowToken(), 0);
            focused.clearFocus();
        }
    }

    private String money(int cents) {
        return String.format(Locale.US, "$%d.%02d", cents / 100, cents % 100);
    }

    private int total() {
        return shirts * TSHIRT_CENTS + mugs * MUG_CENTS;
    }

    private void showLogin() {
        screen("Sign in");
        EditText username = field(R.id.username, "Username", InputType.TYPE_CLASS_TEXT);
        EditText password = field(R.id.password, "Password",
                InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        TextView error = label(R.id.error_message, "");
        error.setVisibility(View.GONE);
        button(R.id.login, "Sign in", () -> {
            String user = username.getText().toString().trim();
            String pass = password.getText().toString();
            hideKeyboard();
            if (user.isEmpty() || pass.isEmpty()) {
                error.setText("Username and password are required");
            } else if ("demo_user".equals(user) && "demo_pass".equals(pass)) {
                shirts = 0;
                mugs = 0;
                showShop();
                return;
            } else {
                error.setText("Invalid username or password");
            }
            error.setVisibility(View.VISIBLE);
        });
    }

    private void showShop() {
        screen("Products");
        TextView badge = label(R.id.cart_badge, "Cart: " + (shirts + mugs));
        label(0, "T-shirt  " + money(TSHIRT_CENTS));
        button(R.id.add_tshirt, "Add T-shirt", () -> {
            shirts++;
            badge.setText("Cart: " + (shirts + mugs));
        });
        label(0, "Mug  " + money(MUG_CENTS));
        button(R.id.add_mug, "Add Mug", () -> {
            mugs++;
            badge.setText("Cart: " + (shirts + mugs));
        });
        button(R.id.open_cart, "View cart", this::showCart);
        button(R.id.logout, "Sign out", () -> {
            shirts = 0;
            mugs = 0;
            showLogin();
        });
    }

    private void showCart() {
        screen("Cart");
        label(R.id.tshirt_quantity, "T-shirt quantity: " + shirts);
        button(R.id.remove_tshirt, "Remove T-shirt", () -> { shirts--; showCart(); })
                .setEnabled(shirts > 0);
        label(R.id.mug_quantity, "Mug quantity: " + mugs);
        button(R.id.remove_mug, "Remove Mug", () -> { mugs--; showCart(); })
                .setEnabled(mugs > 0);
        label(R.id.cart_total, "Total: " + money(total()));
        button(R.id.checkout, "Checkout", this::showCheckout)
                .setEnabled(shirts + mugs > 0);
        button(R.id.continue_shopping, "Continue shopping", this::showShop);
    }

    private void showCheckout() {
        screen("Checkout");
        EditText name = field(R.id.shipping_name, "Name", InputType.TYPE_CLASS_TEXT);
        EditText postal = field(R.id.shipping_zip, "Postal code", InputType.TYPE_CLASS_TEXT);
        TextView error = label(R.id.error_message, "");
        error.setVisibility(View.GONE);
        button(R.id.place_order, "Place demo order", () -> {
            hideKeyboard();
            if (name.getText().toString().trim().isEmpty()
                    || postal.getText().toString().trim().isEmpty()) {
                error.setText("Name and postal code are required");
                error.setVisibility(View.VISIBLE);
                return;
            }
            String price = money(total());
            shirts = 0;
            mugs = 0;
            screen("Order confirmed");
            label(R.id.confirmation_total, "Paid in demo: " + price);
            button(R.id.back_to_shop, "Back to products", this::showShop);
        });
        button(R.id.back_to_cart, "Back to cart", this::showCart);
    }
}
