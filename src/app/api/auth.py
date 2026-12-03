from fastapi import APIRouter, HTTPException, Request, Depends
from slowapi import Limiter
from slowapi import get_remote_address
from src.app.db import UserRepository, FamilyRepository
from src.app.limiter import limiter
from src.app.schemas.auth import RegisterUser
from src.app.dependencies import validation_authorization
from src.app.config import logger

app = APIRouter()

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