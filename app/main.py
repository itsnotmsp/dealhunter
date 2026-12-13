from fastapi import FastAPI
from app import database

app = FastAPI(title="Extreme Deal Hunter")
database.init_db()


@app.get("/")
def root():
    return {"status": "ok", "message": "Extreme Deal Hunter is running"}


@app.get("/products")
def products():
    return database.get_products_with_stats()