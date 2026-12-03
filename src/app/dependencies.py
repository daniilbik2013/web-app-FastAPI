from fastapi import Depends

def get_task_repo(request: Request) -> TaskRepository:
    return request.app.state.task_repo

def get_user_repo(request: Request) -> UserRepository:
    return request.app.state.user_repo

def get_family_repo(request: Request) -> FamilyRepository:
    return request.app.state.family_repo

async def validation_authorization(request: Request):
    if not request.cookies.get('user_id'):
        raise HTTPException(401, 'Вы не авторизованы')

async def validation_role(request: Request, user_repo: UserRepository = Depends(get_user_repo)):
    await validation_authorization(request)
    data_user = await user_repo.get_user(int(request.cookies.get('user_id')))
    if not data_user:
        raise HTTPException(404, 'Не удалось получить данные о пользователе, пользователях')
    elif data_user.family_id == None:
        raise HTTPException(400, 'У вас нет семьи, создайте ее или присоединитесь к уже')
    elif data_user.role != 'parent':
        raise HTTPException(400, 'Это действие может совершать только родитель')