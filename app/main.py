from fastapi import FastAPI
from app.routers import users, auth, articles

# створюємо головний інстанс апки
app = FastAPI(
    title="chi it api",
    description="simple rest api for articles and users",
    version="1.0.0"
)

# підрубаємо роутери з інших файлів
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(articles.router)

# лівнес проба, щоб докер або кубер розумів, що сервіс живий
@app.get("/health", tags=["system"])
async def health_check():
    return {"status": "ok", "message": "still alive"}