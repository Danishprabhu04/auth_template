from fastapi import FastAPI
from app.routers import auth, google_auth
from app.config.database import settings

app = FastAPI(title="Authentication API", version="1.0.0")

# Include routers
app.include_router(auth.router)
app.include_router(google_auth.router)

@app.get("/")
def read_root():
    return {"message": "Authentication API is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}