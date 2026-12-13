from fastapi import FastAPI

app = FastAPI(title="Extreme Deal Hunter")

@app.get("/")
def root():
    return {"status": "ok", "message": "Extreme Deal Hunter is running"}