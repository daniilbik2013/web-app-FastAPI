import asyncpg
from src.app.db.core import logger
from src.app.db.models import User

class UserRepository:
    # db_pool comes from the app.py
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
                success = await conn.execute(
                    'UPDATE users SET family_id = NULL WHERE id = $1', user_id
                )
                if success == "UPDATE 0":
                    return None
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
    
    async def get_user_assigned_to(self, task_id: int):
        query = """
        SELECT u.id, u.name
        FROM tasks t
        JOIN users u ON t.assigned_to = u.id
        WHERE t.id = $1
        """
        try:
            async with self.db_pool.acquire() as conn:
                success = conn.fetchrow(query, task_id)
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return None
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте удаления пользователя: {e}")
            return None
    
    async def get_reward(self, task_id: int, user_id: int, reward: int, family_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                async with conn.transaction():
                    update_balance = await conn.execute("UPDATE users SET balance = balance + $1 WHERE id = $2", reward, user_id)
                    if update_balance == "UPDATE 0":
                        return None
                    update_budget = await conn.execute("UPDATE families SET budget = budget - $1 WHERE id = $2", reward, family_id)
                    if update_budget == "UPDATE 0":
                        return None
                    delete = await conn.execute("DELETE FROM tasks WHERE id = $1", task_id)
                    if not delete:
                        return None
                    return True
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте пополнения баланса пользователя: {e}")
            return False
        
    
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