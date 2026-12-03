from fastapi import APIRouter, HTTPException, Request, Depends
from slowapi import Limiter
from slowapi.util import get_remote_address
from src.app.db import TaskRepository, UserRepository, FamilyRepository
from src.app.limiter import limiter
from src.app.dependencies import validation_role, validation_authorization

app = APIRouter()

@app.get('/', response_class=HTMLResponse)
@limiter.limit('60/minute')
async def registration(request: Request):
    user_id = request.cookies.get('user_id')
    if user_id:
        return RedirectResponse(url='/app', status_code=303)
    return templates.TemplateResponse(
        'register.html',
        context={'request': request}
    )


@app.get('/app', response_class=HTMLResponse)
@limiter.limit('30/minute')
async def app_page(request: Request, user_repo: UserRepository = Depends(get_user_repo)):
    user_id = request.cookies.get("user_id")
    
    if not user_id:
        return RedirectResponse(url='/', status_code=303)
    
    user_data = await user_repo.get_user(int(user_id))
    
    role = user_data.role
    
    if role == 'parent':
        return RedirectResponse(url='/ui/parent', status_code=303)
    elif role == 'child':
        return RedirectResponse(url='/ui/child', status_code=303)
    else:
        return HTMLResponse('Произошла ошибка. Попробуйте заново')


@app.get('/ui/parent', response_class=HTMLResponse)
@limiter.limit('30/minute')
async def ui_parent(request: Request, user_repo: UserRepository = Depends(get_user_repo), family_repo: FamilyRepository = Depends(get_family_repo), task_repo: TaskRepository = Depends(get_task_repo)):
    user_id = request.cookies.get('user_id')
    await validation_authorization(request)
    user_data = await user_repo.get_user(int(user_id))
    if not user_data:
        raise HTTPException(400, 'Данного пользователя не существует')
    
    family_data = None
    tasks = []
    creator= "Неизвестен"
    
    if user_data.family_id:
        family_data = await family_repo.get_family(user_data.family_id)
        creator = await family_repo.get_creator(family_data["id"])
        tasks = await task_repo.get_all_tasks(user_data.family_id)
    if user_data.role != 'parent':
        raise HTTPException(400, 'Данная страница только для родителей')
    return templates.TemplateResponse(
        'index.html',
        context={
            'request': request,
            'user_data': user_data,
            'creator_name': creator,
            'family_data': family_data,
            'tasks': tasks
        }
    )
    
@app.get('/ui/child', response_class=HTMLResponse)
@limiter.limit('30/minute')
async def ui_child(request: Request, user_repo: UserRepository = Depends(get_user_repo), family_repo: FamilyRepository = Depends(get_family_repo), task_repo: TaskRepository = Depends(get_task_repo)):
    
    await validation_authorization(request)
    user_id = request.cookies.get('user_id')
    user_data = await user_repo.get_user(int(user_id))
    if not user_data:
        raise HTTPException(400, 'Данного пользователя не существует')
    
    family_data = None
    tasks = []
    creator = "Неизвестен"
    
    if user_data.family_id:
        family_data = await family_repo.get_family(int(user_data.family_id))
        creator = await family_repo.get_creator(family_data["id"])
        tasks = await task_repo.get_all_tasks(user_data.family_id)
    if user_data.role != 'child':
        raise HTTPException(400, 'Данная страница только для детей')
    return templates.TemplateResponse(
        'child.html',
        context={
            'request': request,
            'family_data': family_data,
            'user_data': user_data,
            'creator_name': creator,
            'tasks': tasks
        }
    )

@app.get('/profile', response_class=HTMLResponse)
@limiter.limit('30/minute')
async def get_profile(request: Request, user_repo: UserRepository = Depends(get_user_repo), family_repo: FamilyRepository = Depends(get_family_repo)):
    await validation_authorization(request)
    user_id = request.cookies.get('user_id')
    user_data = await user_repo.get_user(int(user_id))
    if user_data:
        family_data = await family_repo.get_family(user_data.family_id)
    return templates.TemplateResponse(
        'profile.html',
        context={'request': request, 'user_data': user_data, 'family_data': family_data}
    )

@app.get('/user/balance', response_class=HTMLResponse)
@limiter.limit('30/minute')
async def user_balance(request: Request, user_repo: UserRepository = Depends(get_user_repo)):
    await validation_authorization(request)
    user_id = request.cookies.get('user_id')
    user_data = await user_repo.get_user(int(user_id))
    if user_data is None:
        raise HTTPException(500, "Не удалось получить данные о пользователе")
    elif user_data is False:
        raise HTTPException(504, "Соединение с базой данных оборвалось. Попробуйте позже")
    return templates.TemplateResponse(
        'balance.html',
        context={'request': request, 'user_data': user_data}
    )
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

@app.get('/add/task', response_class=HTMLResponse)
@limiter.limit('30/minute')
async def add_task(request: Request, user_repo: UserRepository = Depends(get_user_repo)):
    await validation_role(request, user_repo)
    user_data = await user_repo.get_user(int(request.cookies.get('user_id')))
    return templates.TemplateResponse(
        'add_task.html',
        context={'request': request}
    )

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