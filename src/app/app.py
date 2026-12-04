from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
from .db import TaskRepository, UserRepository, FamilyRepository, NotEnoughMoneyError
from dotenv import load_dotenv
import os
import uvicorn
import asyncpg
from src.app.limiter import limiter

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    db_pool = await asyncpg.create_pool(
        dsn = os.getenv('DB_SETTING'),
        min_size=2,
        max_size=10,
        command_timeout=30,
        max_inactive_connection_lifetime=300
    )
    app.state.task_repo = TaskRepository(db_pool)
    app.state.user_repo = UserRepository(db_pool)
    app.state.family_repo = FamilyRepository(db_pool)
    yield
    await db_pool.close()

app = FastAPI(lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
templates = Jinja2Templates(directory='src/app/templates')
app.mount("/static", StaticFiles(directory="src/app/static"), name="static")
app.mount("/pictures", StaticFiles(directory="src/app/pictures"), name="pictures")
favicon_path = os.path.join('src/app/favicon', 'favicon.ico')

@app.get('/favicon.ico', include_in_schema=False)
async def favicon():
    return FileResponse(favicon_path)

app.include_router(api.pages)
app.include_router(api.auth)
app.include_router(api.family)
app.include_router(api.tasks)
app.include_router(api.users)

if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000)
