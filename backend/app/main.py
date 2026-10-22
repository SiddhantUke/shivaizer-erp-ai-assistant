from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.db import AnalyticsSession
from app.routers import assistant, auth, reports

app = FastAPI(title="Shivaizer ERP AI Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(reports.router)
app.include_router(assistant.router)


@app.get("/")
def root():
    return {"message": "Shivaizer ERP AI Assistant API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db-check")
def db_check():
    with AnalyticsSession() as session:
        tenants = session.execute(
            text("SELECT COUNT(*) FROM tenants")
        ).scalar()
        users = session.execute(
            text("SELECT COUNT(*) FROM app_users")
        ).scalar()
    return {"tenants": tenants, "users": users}
