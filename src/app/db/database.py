from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
import asyncpg
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class NotEnoughMoneyError(Exception):
    pass

class Task(BaseModel):
    id: int
    family_id: int
    title: str = Field(min_length=5, max_length=100)
    description: str = Field(min_length=10, max_length=300)
    reward: int
    assigned_to: Optional[int] = None
    created_at: datetime

class User(BaseModel):
    id: int
    name: str
    username: str
    balance: int
    family_id: Optional[int] = None
    role: str
    created_at: datetime

#======= CLASS-REPOSITORY USER =======#

class UserRepository:
    def __init__(self, db_pool):
        self.db_pool = db_pool
    
    async def add_user(self, name, username, password_hash, role):
        try:
            async with self.db_pool.acquire() as conn:
                user_id = await conn.fetchval(
                    "INSERT INTO users(name, username, password_hash, role) VALUES($1, $2, $3, $4) RETURNING id", 
                    name, username, password_hash, role
                )
                return user_id
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте добавления пользователя: {e}")
            return False
    
    
    async def delete_user_family(self, user_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                await conn.execute(
                    'UPDATE users SET family_id = NULL WHERE id = $1', user_id
                )
                return True
        except Exception as e:
            logger.error(f'Произошла ошибка при удалении пользователя из семьи: {e}')
            return False
    
    async def get_all_user(self, family_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                rows = await conn.fetch(
                    "SELECT * FROM users WHERE family_id = $1", family_id
                )
                return [User(**dict(row)) for row in rows]
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте запроса данных: {e}")
            return False
    
    async def get_user(self, user_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                row = await conn.fetchrow(
                    "SELECT * FROM users WHERE id = $1", user_id
                )
                if row is None:
                    return None
                return User(**dict(row))
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return None
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте запроса данных: {e}")
            return None
    
    async def delete_user(self, user_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                success = await conn.execute('DELETE user FROM users WHERE id = $1', user_id)
                return True if success else None
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте удаления пользователя: {e}")
            return False

#======= CLASS-REPOSITORY FAMILY =======#

class FamilyRepository:
    def __init__(self, db_pool):
        self.db_pool = db_pool
    
    async def add_family(self, name, user_id: int, invite_code):
        try:
            async with self.db_pool.acquire() as conn:
                async with conn.transaction():
                    family_id = await conn.fetchval(
                        "INSERT INTO families(name, invite_code) VALUES($1, $2) RETURNING id", 
                        name, invite_code
                    )
                    
                    await conn.execute(
                        "UPDATE users SET family_id = $1, role='parent' WHERE id = $2",
                        family_id, user_id
                    )
                    return family_id
        except Exception as e:
            logger.critical(f"Ошибка при создании семьи: {e}")
            return False
    
    async def get_family(self, family_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                row = await conn.fetchrow(
                    "SELECT * FROM families WHERE id = $1", family_id
                )
                if row is None:
                    return None
                return dict(row)
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return None
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте запроса данных семьи: {e}")
            return None

    async def join_family(self, user_id: int, invite_code: str):
        try:
            async with self.db_pool.acquire() as conn:
                family_id = await conn.fetchval(
                    "SELECT id FROM families WHERE invite_code = $1 RETURNING id;", invite_code
                )
                
                if family_id is None:
                    return None
                
                status = await conn.execute(
                    "UPDATE users SET family_id = $1 WHERE id = $2", 
                    family_id, user_id
                )
                if status == 'UPDATE 0':
                    return None
                return True
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте добавления в семью: {e}")
            return False
    
    async def get_family_invite_code(self, invite_code: str):
        try:
            async with self.db_pool.acquire() as conn:
                rows = await conn.fetchrow(
                    "SELECT * FROM families WHERE invite_code = $1", invite_code
                )
                if rows:
                    return dict(rows)
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте выдачи данных семьи по invite_code: {e}")
            return False
    
    async def get_creator(self, family_id:int):
        try:
            async with self.db_pool.acquire() as conn:
                row = await conn.fetchrow ("SELECT name FROM users WHERE family_id = $1 AND role = 'parent' LIMIT 1", family_id)
                if row:
                    return dict(row)
                return None
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"The connection to the database was lost: {e}")
            return False
        except Exception as e:
            logger.critical(f"Database error in get_creator(FamilyRepository) {e}")
            return False
    #======= FAMILY BUDGET =======#
    
    async def update_budget(self, contribution, family_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                await conn.execute(
                    "UPDATE families SET budget = budget + $1 WHERE id = $2", 
                    contribution, family_id
                )
                return True
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте изменения бюджета: {e}")
            return False
    
    async def delete_budget(self, family_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                async with conn.transaction():
                    delete = await conn.execute("UPDATE families SET budget = 0 WHERE id = $1", family_id)
                    if not delete:
                        return None
                    tasks_delete = await conn.execute("DELETE tasks WHERE family_id = $1", family_id)
                    if not task_delete:
                        return None
                    return True
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте обнуления бюджета: {e}")
            return False

#======= CLASS-REPOSITORY TASK =======#

class TaskRepository:
    def __init__(self, db_pool):
        self.db_pool = db_pool

    async def update_task(self, title: str, description: str, reward: int, task_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                await conn.execute(
                    "UPDATE tasks SET title = $1, description = $2, reward = $3 WHERE id = $4", title, description, reward, task_id
                )
                return True
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f'Ошибка в обновлении задачи (Строка № 78): {e}')
            return False

    async def delete_task(self, task_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                await conn.execute(
                    "DELETE FROM tasks WHERE id = $1", task_id
                )
                return True
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f'Ошибка в удалении задачи (Строка № 89): {e}')
            return False

    async def add_task(self, title, description, reward, family_id):
        try:
            async with self.db_pool.acquire() as conn:
                async with conn.transaction():
                    row = await conn.fetchrow(
                        'SELECT budget FROM families WHERE id = $1 FOR UPDATE', family_id
                    )
                    if row is None:
                        logger.error('Семья не найдена')
                        return None
                    budget = row['budget']
                    if reward > float(budget):
                        return NotEnoughMoneyError('Не достаточно бюджета на создание задачи')
                    
                    task_id = await conn.fetchval(
                        "INSERT INTO tasks(title, description, reward, assigned_to, family_id) VALUES ($1, $2, $3, NULL, $4) RETURNING id", 
                        title, description, reward, family_id
                    )
                    if not task_id:
                        logger.critical(f'Задача не создалась, family_id: {family_id}')
                        return None
                    
                    await conn.execute(
                        'UPDATE families SET budget = budget - $1 WHERE id = $2', reward, family_id
                    )
                    
                    return task_id

        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте добавления задачи: {e}")
            return False

    async def get_all_tasks(self, family_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                rows = await conn.fetch(
                    "SELECT * FROM tasks WHERE family_id = $1 ORDER BY created_at DESC", family_id
                )
                return [Task(**dict(row)) for row in rows]
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return None
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте запроса данных: {e}")
            return None

    async def get_task(self, id: int):
        try:
            async with self.db_pool.acquire() as conn:
                row = await conn.fetchrow(
                    "SELECT * FROM tasks WHERE id = $1", id
                )
                if row is None:
                    return None
                return Task(**dict(row))
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return None
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте запроса данных: {e}")
            return None