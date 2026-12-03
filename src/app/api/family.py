from fastapi import APIRouter, HTTPException, Request, Depends
from slowapi import Limiter
from slowapi import get_remote_address
from src.app.db import UserRepository, FamilyRepository
from src.app.dependencies import validation_role, validation_authorization
from src.app.limiter import limiter
from src.app.schemas.family import RegisterFamily

app = APIRouter()

@app.post('/api/add/family')
@limiter.limit('5/minute')
async def api_add_family(data: RegisterFamily, request: Request, user_repo: UserRepository = Depends(get_user_repo), family_repo: FamilyRepository = Depends(get_family_repo)):
    await validation_authorization(request)
    data_user = await user_repo.get_user(int(request.cookies.get('user_id')))
    if not data_user:
        raise HTTPException(400, 'Не удалось получить данные о пользователе, пользователях')
    elif data_user.role != 'parent':
        raise HTTPException(400, 'Это действие может совершать только родитель')
    invite_code = secrets.token_urlsafe(9)
    family_id = await family_repo.add_family(data.name, int(request.cookies.get('user_id')), invite_code)
    if not family_id:
        raise HTTPException(400, 'Не удалось создать семью')
    logger.info('Удачное создание семьи')
    return {'status': 'ok', 'invite_code': invite_code}


@app.patch('/leave/family')
@limiter.limit('5/minute')
async def api_delete_user_from_family(request: Request, user_repo: UserRepository = Depends(get_user_repo)):
    await validation_authorization(request)
    user_id = request.cookies.get('user_id')
    user_to_kick = await user_repo.get_user(int(user_id))
    if user_to_kick.role == 'parent':
        raise HTTPException(400, 'Родитель не может выйти из семьи')
    success = await user_repo.delete_user_family(int(user_id))
    if not success:
        raise HTTPException(400, 'Не получилось удалить пользователя из семьи')
        logger.error('Не удалось удалить пользователя из семьи')
    return {'status': 'ok'}

@app.post('/api/get/family')
@limiter.limit('30/minute')
async def api_get_family(request: Request, user_repo: UserRepository = Depends(get_user_repo), family_repo: FamilyRepository = Depends(get_family_repo)):
    user_id = request.cookies.get('user_id')
    await validation_authorization(request)
    user_data = await user_repo.get_user(int(user_id))
    if not user_data:
        raise HTTPException(404, 'Не удалось найти данные по пользователю')
    data = await request.json()
    invite_code = data.get('invite_code')
    family_data = await family_repo.get_family_invite_code(invite_code)
    if not family_data:
        raise HTTPException(404, 'Не удалось найти данные по этому коду приглашения')
    creator = await family_repo.get_creator(family_data["id"])
    return {'status': 'ok', 'family_data': family_data, 'user_data': user_data, 'creator_name': creator}

@app.patch('/api/family/join')
@limiter.limit('5/minute')
async def api_family_join(
    request: Request,
    user_repo: UserRepository = Depends(get_user_repo),
    family_repo: FamilyRepository = Depends(get_family_repo)
    ):
    await validation_authorization(request)
    user_id = request.cookies.get('user_id')
    user_data = await user_repo.get_user(int(user_id))
    data = await request.json()
    invite_code = data.get('invite_code')
    success_join = await family_repo.join_family(
        user_id=user_data.id,
        invite_code=invite_code
    )
    if success_join is None or success_join is False:
        raise HTTPException(500, 'Произошла ошибка добавления в семью, попробуйте позже')
    return {'status': 'ok'}

@app.patch('/update/budget')
@limiter.limit('10/minute')
async def update_budget(data: ItemGet, request: Request, user_repo: UserRepository = Depends(get_user_repo), family_repo: FamilyRepository = Depends(get_family_repo)):
    user_id = request.cookies.get('user_id')
    await validation_role(request, user_repo)
    user_data = await user_repo.get_user(int(user_id))
    result = await family_repo.update_budget(int(data.budget), user_data.family_id)
    if result is False:
        raise HTTPException(500, 'Проблемы с базой данных')
    return {'status': 'ok'}


@app.patch('/reset/budget')
@limiter.limit('10/minute')
async def reset_budget(request: Request, user_repo: UserRepository = Depends(get_user_repo), family_repo: FamilyRepository = Depends(get_family_repo)):
    await validation_role(request, user_repo)
    user_id = request.cookies.get('user_id')
    user_data = await user_repo.get_user(int(user_id))
    result = await family_repo.delete_budget(user_data.family_id)
    if result is False:
        raise HTTPException(500, 'Проблемы с базой данных')
    return {'status': 'ok'}