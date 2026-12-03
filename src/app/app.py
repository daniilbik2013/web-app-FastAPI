from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, ValidationError, Field
from contextlib import asynccontextmanager
from src.app.db.database import TaskRepository, UserRepository, FamilyRepository, NotEnoughMoneyError
import secrets
import uvicorn
import asyncpg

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

limiter = Limiter(key_func=get_remote_address)
app = FastAPI(lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
templates = Jinja2Templates(directory='src/app/templates')
app.mount("/static", StaticFiles(directory="src/app/static"), name="static")
app.mount("/pictures", StaticFiles(directory="src/app/pictures"), name="pictures")
favicon_path = os.path.join('src/app/favicon', 'favicon.ico')

#======= GET FAVICON.ICO =======#

@app.get('/favicon.ico', include_in_schema=False)
async def favicon():
    return FileResponse(favicon_path)

@app.post("/logout")
@limiter.limit("5/minute")
async def logout(request: Request):
    await validation_authorization(request)
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(key="user_id")
    return response

@app.delete('/delete/account')
@limiter.limit('3/minute')
async def delete_account(request: Request, user_repo: UserRepository = Depends(get_user_repo)):
    
    await validation_authorization(request)
    user_id = request.cookies.get('user_id')
    
    success_delete_account = await user_repo.delete_user(int(user_id))
    if success_delete_account is None:
        raise HTTPException(400, 'Произошли технические неполадки. Попробуйте позже')
        logger.error('Не удалось удалить пользователя из базы, пользователь # ', user_id)
    return {'status': 'ok'}

#======= REGISTER GET PAGE =======#

@app.get('/add/task', response_class=HTMLResponse)
@limiter.limit('30/minute')
async def add_task(request: Request, user_repo: UserRepository = Depends(get_user_repo)):
    await validation_role(request, user_repo)
    user_data = await user_repo.get_user(int(request.cookies.get('user_id')))
    return templates.TemplateResponse(
        'add_task.html',
        context={'request': request}
    )

#======= REGISTER API ROUTERS =======#

@app.post('/api/register')
@limiter.limit('5/minute')
async def api(request: Request, data: RegisterUser, user_repo: UserRepository = Depends(get_user_repo)):
    hashed_pw = password_hash.hash(data.password)
    user_data = await user_repo.add_user(data.name, data.username, hashed_pw, data.role)
    if user_data is None:
        raise HTTPException(500, 'Не удалось занести ваши данные в базу данных')
        logger.error('Произошла ошибка регистрации с пользователем ', request.cookies.get('user_id'))
    response = JSONResponse({"status": "ok", "user_id": user_data})
    response.set_cookie(
        key="user_id",
        value=str(user_data),
        httponly=True,
        max_age=86400
    )
    return response

#======= TASKS GET PAGE =======#

@app.get('/add/task', response_class=HTMLResponse)
@limiter.limit('30/minute')
async def add_task(request: Request, user_repo: UserRepository = Depends(get_user_repo)):
    await validation_role(request, user_repo)
    user_data = await user_repo.get_user(int(request.cookies.get('user_id')))
    return templates.TemplateResponse(
        'add_task.html',
        context={'request': request}
    )

@app.get('/hot/tasks', response_class=HTMLResponse)
@limiter.limit('30/minute')
async def hot_tasks(request: Request, user_repo: UserRepository = Depends(get_user_repo), task_repo: TaskRepository = Depends(get_task_repo)):
    await validation_authorization(request)
    user_id = request.cookies.get("user_id")
    user_data = await user_repo.get_user(int(user_id))
    if user_data is None or user_data is False:
        raise HTTPException(500, "Не удалось получить данные о пользователе.")
    hot_tasks = await task_repo.get_hot_tasks(int(user_id))
    if hot_tasks is None:
        raise HTTPException(400, "У вас нет активных задач")
    elif hot_tasks is False:
        raise HTTPException(504, "Соединение с сервером оборвалось. Попробуйте позже")
    return templates.TemplateResponse(
        "hot_task.html",
        context={"request": request, "hot_tasks": hot_tasks}
    )

#======= TASKS API ROUTERS =======#

@app.post('/api/add/task')
@limiter.limit('10/minute')
async def api_add_task(data: CreateTask, request: Request, user_repo: UserRepository = Depends(get_user_repo), task_repo: TaskRepository = Depends(get_task_repo)):
    user_id = request.cookies.get('user_id')
    await validation_role(request, user_repo)
    user_data = await user_repo.get_user(int(user_id))
    task_id = await task_repo.add_task(
        title=data.title,
        description=data.description,
        reward=data.reward,
        family_id=int(user_data.family_id)
    )
    
    if not task_id:
        raise HTTPException(500, 'Ошибка создания задачи')
        logger.error('Произошла ошибка создания задачи id ', task_id)
    
    if task_id is NotEnoughMoneyError:
        raise HTTPException(400, 'У вас нет столько денег для создания данной задачи')
    
    return {'status': 'ok', 'task_id': task_id}


@app.patch('/api/update/task/{task_id}')
@limiter.limit('10/minute')
async def api_task_update(data: CreateTask, task_id: int, request: Request, user_repo: UserRepository = Depends(get_user_repo), task_repo: TaskRepository = Depends(get_task_repo)):
    user_data = await user_repo.get_user(int(request.cookies.get('user_id')))
    await validation_role(request, user_repo)
    task_id_new = await task_repo.update_task(
        title=data.title,
        description=data.description,
        reward=data.reward,
        task_id=task_id
    )
    if not task_id_new:
        raise HTTPException(400, 'Не удалось изменить задание')
        logger.error('Ошибка редактирования задачи, пользователь ', user_data.id)
    
    return {'status': 'ok'}

async def handle_task_completion(task_id: int, task_repo: TaskRepository, user_repo: UserRepository):
    task_data = await task_repo.get_task(task_id)
    if not task_data:
        raise HTTPException(404, "Задача не найдена")
    
    if not task_data.assigned_to:
        raise HTTPException(500, "Не удалось узнать пользователя, занявшего задачу")
    
    family_id = task_data.family_id
    if not family_id:
        raise HTTPException(500, "Не нашлась семья с такой задачей")
        
    success = await user_repo.get_reward(task_id, task_data.assigned_to, task_data.reward, family_id)
    if success in (None, False):
        raise HTTPException(500, "Не получилось выдать награду пользователю")

async def handle_task_cancelled(task_id: int, task_repo: TaskRepository, family_repo: FamilyRepository):
    task_data = await task_repo.get_task(task_id)
    if task in (None, False):
        raise HTTPException(404, "Задача не найдена")
    elif not task_data.family_id:
        raise HTTPException(500, "Не нашлась семья с такой задачей")
    elif not task_data.reward:
        raise HTTPException(500, "Не нашлась награда за данную задачу")
    success = await family_repo.update_budget(task_data.reward, task_data.family_id)
    if success in (None, False):
        raise HTTPException(500, "Не удалось отменить задачу. Попробуйте позже")

@app.patch('/api/task/update/status/{taskId}')
@limiter.limit('10/minute')
async def api_update_status_task(request: Request, taskId: int, task_repo: TaskRepository = Depends(get_task_repo), user_repo: UserRepository = Depends(get_user_repo)):
    
    await validation_authorization(request)
    user_id = request.cookies.get("user_id")
    data = await request.json()
    new_status = data.get('status')
    
    if new_status == 'completed':
        await handle_task_completion(int(taskId), task_repo, user_repo)
    elif new_status == "new":
        await handle_task_cancelled(int(taskId) task_repo, family_repo)
    
    success_update_status = await task_repo.update_status(int(taskId), new_status)
    user_data = await user_repo.get_user(int(user_id))
    
    if success_update_status is None:
        raise HTTPException(500, 'Не получилось изменить статус у данной задачи')
    elif user_data is None:
        raise HTTPException(500, 'Не получилось узнать данные пользователя')
    elif success_update_status is False or user_data is False:
        raise HTTPException(504, 'Оборвалось соединение с базой данных. Попробуйте позже')
    
    success_task_assigned = await task_repo.update_assigned(
        task_id=taskId,
        user_id=user_data.id
    )
    if success_task_assigned is None:
        raise HTTPException(500, "Не удалось занять задачу")
    elif success_task_assigned is False:
        raise HTTPException(500, "Оборвалось соединение с базой данных. Попробуйте позже")
    return {'status': 'ok'}

@app.delete('/api/delete/task/{task_id}')
@limiter.limit('10/minute')
async def api_delete_task(task_id: int, request: Request, user_repo: UserRepository = Depends(get_user_repo), task_repo: TaskRepository = Depends(get_task_repo)):
    await validation_role(request, user_repo)
    result = await task_repo.delete_task(int(task_id))
    if not result:
        raise HTTPException(400, 'Не удалось удалить задание')
        logger.error('Не удалось удалить задачу id ', task_id)
    
    logger.info('Удачное удаление задачи id ', task_id)
    return {'status': 'ok'}

if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000)