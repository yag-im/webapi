# browser-session Specification

## Purpose

Describes webapi-internal handling of browser sessions: the active-user check at sign-in and the two identity mechanisms used by its routes. Shared contracts and system context live in the `yag-specs` store.

## Requirements

### Requirement: Inactive users cannot start a browser session
webapi SHALL put `user_id` in the cookie only when yagsvc returns `is_active=true`. After that, `/auth/verify`, `/auth/logout` and cookie-based routes SHALL NOT re-check `is_active`.
Owner: webapi · [Confirmed] · Evidence: webapi `api/auth.py:113-124,204-208`. Issue: X-12.

#### Scenario: User deactivated after sign-in
- **WHEN** a signed-in user's `is_active` becomes false
- **THEN** their existing cookie keeps passing `/auth/verify`

### Requirement: Two identity mechanisms inside webapi
webapi SHALL resolve identity in two ways:
- **Optional cookie identity** (`CurrentUser`) on `/api/apps/search`, `/auth/verify*` and `/auth/logout`. With no cookie user, `/api/apps/search` SHALL serve the request anonymously.
- **Gateway header** `x-auth-uid` on `/api/accounts/*`, trusted with no cookie check. A missing header SHALL give 401; a non-numeric header SHALL give 500.

`/api/apps/{id}`, `/api/apps/search/acl` and `/api/status` SHALL use no identity.
Owner: webapi · [Confirmed] · Evidence: webapi `api/auth.py:113-127`, `api/app.py:20-32`, `api/account.py:24-33`. Issue: X-54.

#### Scenario: Anonymous search
- **WHEN** a visitor without a session cookie searches the catalogue
- **THEN** webapi sends `user_id=null` to yagsvc, and teen-mode filtering applies

#### Scenario: Signed-in search
- **WHEN** a signed-in visitor searches
- **THEN** webapi resolves the user from the cookie through yagsvc `GET /users/{id}` and forwards that id
