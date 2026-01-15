from fastapi import FastAPI
from app.database import Base, engine
from app import models
from app.routes import auth, employees

app = FastAPI(title="Habot Employee API")

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(employees.router)

@app.get("/")
def health():
    return {"status": "running"}
