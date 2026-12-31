# Postman API Collections

## VPN API (sanitized reference)

The sanitized collection retains 39 top-level requests/items for authentication, account workflows, servers, plans, subscriptions, notifications, and related API operations.

Import `collections/GnuVPN.postman_collection.json` into Postman. Configure a local environment before execution:

- `baseUrl`: URL for an authorized test environment
- `apiVersion`: API version where a request uses the variable
- `test_host`: explicit Host header for approved tests; defaults to the non-resolving `example.invalid`
- `token`, `access_token`, `signup_token`: tokens obtained from your own test session
- `email` and `password`: credentials for your dedicated test account

Some requests retain explicit API versions in the URL. Company-specific header values, network IPs, and device/analytics identifiers are now synthetic fixtures. The file retains its historical filename for compatibility. Review a request before sending it, use only a dedicated authorized test environment/account, and do not run state-changing operations in bulk or against production. The collection has been checked structurally; no live target was contacted to verify this anonymization.

## GoRest API

Import `collections/GoRest.postman_collection.json` to explore the create, update, get, and delete user workflow. Configure `base_url`, `auth_token`, and `user_id` in Postman.
