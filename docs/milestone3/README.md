# Milestone 3: Dockerized Release

This folder holds the release artefacts for Milestone 3:

| Path | What it is |
|---|---|
| `docker-compose.yml` | Starts and connects the backend and frontend from the release images |
| `backend/Dockerfile` | Builds the backend image (FastAPI + uvicorn, demo data included) |
| `frontend/Dockerfile` | Builds the frontend image (React app built with Node, served by nginx) |
| `frontend/nginx.conf` | nginx config: serves the app and forwards `/api/*` to the backend |
| `data/` | Demo data baked into the backend image: `users.json`, `restaurants.json`, `orders.json` |

The canonical copies live in `backend/`, `frontend/` and the repo root. `./build-release.sh --sync-docs` refreshes this folder from them.

## Run the release

Requirements: Docker with Docker Compose v2 (Docker Desktop includes both). Nothing else needs installing, and no configuration needs editing.

1. Download `double-double-m3.zip` from the `m3-release` GitHub release and unzip it. It contains `backend-m3.tar`, `frontend-m3.tar`, `docker-compose.yml` and a short `README.txt`. (The two tars are also attached to the release on their own.)
2. Load the images, from inside the unzipped `double-double-m3` folder:

   ```bash
   docker load -i backend-m3.tar
   docker load -i frontend-m3.tar
   ```
3. Start the app from inside the `double-double-m3` folder:

   ```bash
   docker compose up
   ```

   The backend starts first; the frontend starts once the backend's health check passes (a few seconds).
4. Open the app:

   | What | URL |
   |---|---|
   | Web app | http://localhost:8080 |
   | API | http://localhost:8000 |
   | Interactive API docs (OpenAPI) | http://localhost:8000/docs |

Stop with `Ctrl+C`, or `docker compose down`. Data changes are kept in a Docker volume between restarts; `docker compose down -v` deletes it so the next start begins again from the original demo data.

The images are built for `linux/amd64`. On Apple Silicon, Docker Desktop runs them through emulation automatically.

### Configuration

All configuration is already in `docker-compose.yml`:

| Setting | Value | Notes |
|---|---|---|
| `SECRET_KEY` | demo value in `docker-compose.yml` | Signs login tokens. Set `SECRET_KEY` in the shell before `docker compose up` to override it. |
| Backend port | `8000` | |
| Frontend port | `8080` (nginx listens on 80 inside the container) | |
| Data | `/app/data` in the backend container | Named volume `backend-data`, seeded from the image |

## Demo accounts

Every account uses the password **`SecurePassword123!`**. The login page also has buttons that fill these in.

| Role | Email | Can |
|---|---|---|
| Customer | `customer.test@example.com` | Browse restaurants, manage the cart, check out, view and track orders, edit profile and address |
| Restaurant owner | `restaurant.test@example.com` | Manage their restaurants and menus, see their restaurants' orders and reports |
| Driver | `driver.test@example.com` | See deliveries ready for pickup, accept them, mark them delivered, view delivery history |
| Admin | `admin.test@example.com` | Reports across all restaurants, update any order's status, manage users and assign restaurant owners |

## Demonstration scenarios

**Standard fulfilment**
1. Sign in as the customer, open a restaurant, add items to the cart and check out. The confirmation shows the recalculated subtotal, GST, PST, service charge and total.
2. Sign in as the admin and open **Orders**. Move the new order `pending → in_progress → delivery_pending`.
3. Sign in as the driver, accept the delivery (order becomes `delivering`), then complete it (order becomes `delivered`).
4. Sign in as the admin or restaurant owner and open **Reports**: revenue, popular items and status counts include the delivered order.

**Unavailable item rejected at checkout:** with an item in the customer's cart, sign in as the restaurant owner and mark that item unavailable. Back as the customer, checkout is rejected with an error, no order is created and the cart is left as it was.

**Price change:** as the restaurant owner, change a menu item's price. A new checkout uses the new price, while orders placed earlier keep the price they were placed at.

**Address change:** as the customer, change the delivery address on the **Account** page. New orders use the new address; earlier orders still show the old one.

**Cancellation and invalid transitions:** as the admin, cancel an order that is `pending`, `in_progress` or `delivery_pending`. A `delivered` or `cancelled` order offers no further transitions, and the API rejects invalid ones with `400`.

## Rebuilding the images (team only)

From a clean checkout of the release tag:

```bash
./build-release.sh
```

This builds both images for `linux/amd64` and writes `double-double-m3.zip` (both tars, `docker-compose.yml` and a `README.txt`) plus the two tars on their own to `release/`. Upload all three files to the GitHub release.
