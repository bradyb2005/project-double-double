# Double Double frontend

React + Vite, styled with the Rubric design language (`src/rubric/`, spec in `src/rubric/DESIGN.md`).

## Run

Start the backend first (`cd backend && uvicorn app.main:app --reload`, port 8000), then:

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```

In dev, Vite proxies `/api/*` to `http://127.0.0.1:8000`, so the backend needs no CORS config.
For a deployed build, set `VITE_API_URL` to the backend's URL (and add CORS middleware to the backend).

## Pages

Sign in at `/login` (or register at `/register`). The app sends each user to the area for their role: customer, restaurant owner or admin. Each area checks the role, and the backend enforces the same rules.

| Route | Page | Data |
|---|---|---|
| `/register` | Registration | `POST /users` |
| `/login` | Sign-in | `POST /login` |
| `/customer` | Browse restaurants (search, cuisine filter, sort) | `GET /restaurants` |
| `/customer/account` | View and edit the signed-in profile | `GET/PUT /users/{id}` |
| `/customer/restaurants/:id` | Restaurant and menu, add to cart | `GET /restaurants/{id}`, `GET /restaurants/{id}/menu` |
| `/customer/cart` | Cart and checkout | `/users/{id}/cart`, `POST /users/{id}/orders/checkout` |
| `/customer/orders` | Order history | `GET /users/{id}/orders` |
| `/customer/orders/:orderId` | Order tracker | `GET /users/{id}/orders/{orderId}` |
| `/customer/orders/confirmation/:orderId` | Order confirmation | |
| `/owner` | Dashboard and order queue | `GET /restaurants/{id}/menu`, `GET /restaurants/{id}/orders` |
| `/owner/account` | Owner profile | `GET/PUT /users/{id}` |
| `/owner/menu` | Menu manager | `GET /restaurants/{id}/menu` |
| `/owner/menu/reorder` | Reorder menu items | `PUT /restaurants/{id}/menu/reorder` |
| `/owner/menu/reorder-categories` | Reorder menu categories | `PUT /restaurants/{id}/menu/reorder` |
| `/owner/restaurants/new` | Add a restaurant (with logo upload) | `POST /restaurants` |
| `/owner/restaurant/edit` | Edit the restaurant being run | `PUT /restaurants/update/{id}` |
| `/owner/restaurants/:id/menu/new` | Add a menu item (with photo upload) | `POST /restaurants/{id}/menu` |
| `/owner/restaurants/:id/menu/:itemId/edit` | Edit a menu item (with photo upload) | `PUT /restaurants/{id}/menu/{itemId}` |
| `/owner/reports` | Reports for the owner's restaurants | `/reports/*` |
| `/admin` | Reports across all restaurants | `/reports/*` |
| `/admin/orders` | Every order; click one to update its status | `GET /orders`, `PUT /admin/orders/{id}/status` |
| `/admin/users` | User list; edit any user's details, role and active status | `GET /users`, `PUT /admin/users/{id}` |
| `/admin/restaurants` | Active restaurants; assign owners, and open any restaurant in the owner pages to edit it | `GET /restaurants`, `PUT /admin/restaurants/{id}/owner` |
| `/admin/account` | Admin profile | `GET/PUT /users/{id}` |
| `/credits` | Photo credits | |

Old paths such as `/restaurants/:id` redirect to their new customer or owner routes.

`src/demoStore.js` now only keeps which restaurant an owner is currently managing (in localStorage) and a few formatting helpers; carts and orders come from the backend.
