# Postman API Collections

## GnuVPN API

The GnuVPN collection retains 39 top-level requests/items for authentication, account workflows, servers, plans, subscriptions, notifications, and related API operations.

Import `collections/GnuVPN.postman_collection.json` into Postman. Configure a local environment before execution:

- `baseUrl`: URL for an authorized test environment
- `apiVersion`: API version where a request uses the variable
- `token`, `access_token`, `signup_token`: tokens obtained from your own test session
- `email` and `password`: credentials for your dedicated test account

Some requests retain explicit API versions in the URL. Review a request before sending it to a target environment.

## GoRest API

Import `collections/GoRest.postman_collection.json` to explore the create, update, get, and delete user workflow. Configure `base_url`, `auth_token`, and `user_id` in Postman.
