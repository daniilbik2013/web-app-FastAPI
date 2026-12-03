import asyncpg
from src.app.db.core import logger

class FamilyRepository:
    # db_pool comes from the app.py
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
                    "SELECT id FROM families WHERE invite_code = $1", invite_code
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