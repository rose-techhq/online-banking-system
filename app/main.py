from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app.routers import admin, auth_routes, customer, mock_bank, transfers

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Online Banking REST API",
    description="A simulated online banking API with account opening, OTP transfers, admin approval, lazy loading, OOP concepts, and Docker support.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth_routes.router)
app.include_router(customer.router)
app.include_router(admin.router)
app.include_router(mock_bank.router)
app.include_router(transfers.router)


@app.get("/")
def root():
    return {"message": "Online Banking API is running"}