from app.routes.admin import router as admin_router
from app.routes.carts import router as carts_router
from app.routes.deliveries import router as deliveries_router
from app.routes.login import router as login_router
from app.routes.orders import router as orders_router
from app.routes.reports import router as reports_router
from app.routes.restaurants import router as restaurant_router
from app.routes.users import router as user_router
from fastapi import FastAPI

app = FastAPI(
    title="Project Double Double API",
    description="Restaurant discovery and menu browsing: list, search and filter restaurants, view details and menus, and manage restaurants and menu items.",
    version="1.0.0",
)

@app.get("/", include_in_schema=False)
def read_root():
    return {"Hello": "World"}

app.include_router(restaurant_router)
app.include_router(user_router)
app.include_router(login_router)
app.include_router(carts_router)
app.include_router(orders_router)
app.include_router(deliveries_router)
app.include_router(reports_router)
app.include_router(admin_router)
