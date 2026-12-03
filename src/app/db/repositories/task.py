import asyncpg
from src.app.db.core import logger, exceptions
from src.app.db.models import Task

class TaskRepository:
    # db_pool comes from the app.py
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

    async def update_status(self, task_id: int, new_status: str):
        try:
            async with self.db_pool.acquire() as conn:
                success = await conn.execute("UPDATE tasks SET status = $1 WHERE id = $2", new_status, task_id)
                if success == "UPDATE 0":
                    return None
                return True
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте добавления задачи: {e}")
            return False
    
    async def update_assigned(self, task_id: int, user_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                status = await conn.execute(
                    "UPDATE tasks SET assigned_to = $1 WHERE id = $2", user_id, task_id
                )
                if status == "UPDATE 0":
                    return None
                return True
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return False
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте добавления задачи: {e}")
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

    async def get_all_tasks(self, family_id):
        query = """
        SELECT t.*, u.name AS assigned_name
        FROM tasks t
        LEFT JOIN users u ON t.assigned_to = u.id
        WHERE t.family_id = $1
        ORDER BY t.status = 'new' DESC
        """
        try:
            async with self.db_pool.acquire() as conn:
                rows = await conn.fetch(query, family_id)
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
    
    async def get_hot_tasks(self, user_id: int):
        try:
            async with self.db_pool.acquire() as conn:
                rows = await conn.fetch(
                    "SELECT * FROM tasks WHERE status = $1 AND assigned_to = $2", "pending", user_id
                )
                if not rows:
                    return []
                return [Task(**dict(row)) for row in rows]
        except (asyncpg.ConnectionDoesNotExistError, OSError) as e:
            logger.critical(f"Пропало соединение с базой: {e}")
            return None
        except Exception as e:
            logger.critical(f"Ошибка в базе данных на моменте запроса данных: {e}")
            return None