"""
Репозиторий для работы с экспертами в базе данных.
"""
import sqlite3
from typing import Optional, List
from core.config import Config
from core.exceptions import DatabaseError
from experts.models import Expert


class ExpertRepository:
    """Репозиторий для работы с экспертами."""
    
    def __init__(self, db_path: str = None):
        """
        Инициализация репозитория.
        
        Args:
            db_path: Путь к файлу базы данных
        """
        self.db_path = db_path or Config.DATABASE_PATH
        self._init_database()
    
    def _get_connection(self) -> sqlite3.Connection:
        """
        Получение соединения с базой данных.
        
        Returns:
            Соединение с БД
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self) -> None:
        """Инициализация структуры базы данных для экспертов."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Таблица экспертов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS experts (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                avatar_emoji TEXT NOT NULL,
                color TEXT NOT NULL,
                specialty TEXT NOT NULL
            )
        """)
        
        # Создаем экспертов по умолчанию, если их еще нет
        from experts.models import DEFAULT_EXPERTS
        for expert in DEFAULT_EXPERTS:
            existing = cursor.execute(
                "SELECT id FROM experts WHERE id = ?", (expert.id,)
            ).fetchone()
            
            if not existing:
                cursor.execute("""
                    INSERT INTO experts (id, name, description, avatar_emoji, color, specialty)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    expert.id,
                    expert.name,
                    expert.description,
                    expert.avatar_emoji,
                    expert.color,
                    expert.specialty
                ))
        
        conn.commit()
        conn.close()
    
    def create_expert(self, expert: Expert) -> Expert:
        """
        Создание нового эксперта.
        
        Args:
            expert: Эксперт для создания
            
        Returns:
            Созданный эксперт
            
        Raises:
            DatabaseError: При ошибке работы с БД
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO experts (id, name, description, avatar_emoji, color, specialty)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                expert.id,
                expert.name,
                expert.description,
                expert.avatar_emoji,
                expert.color,
                expert.specialty
            ))
            
            conn.commit()
            return expert
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Ошибка при создании эксперта: {str(e)}")
        finally:
            conn.close()
    
    def get_expert(self, expert_id: str) -> Optional[Expert]:
        """
        Получение эксперта по ID.
        
        Args:
            expert_id: ID эксперта
            
        Returns:
            Эксперт или None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            row = cursor.execute(
                "SELECT * FROM experts WHERE id = ?", (expert_id,)
            ).fetchone()
            
            if not row:
                return None
            
            return self._row_to_expert(row)
        finally:
            conn.close()
    
    def get_all_experts(self) -> List[Expert]:
        """
        Получение всех экспертов.
        
        Returns:
            Список всех экспертов
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            rows = cursor.execute("SELECT * FROM experts ORDER BY name").fetchall()
            return [self._row_to_expert(row) for row in rows]
        finally:
            conn.close()
    
    def update_expert(self, expert: Expert) -> Expert:
        """
        Обновление эксперта.
        
        Args:
            expert: Эксперт с обновленными данными
            
        Returns:
            Обновленный эксперт
            
        Raises:
            DatabaseError: При ошибке работы с БД
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE experts 
                SET name = ?, description = ?, avatar_emoji = ?, color = ?, specialty = ?
                WHERE id = ?
            """, (
                expert.name,
                expert.description,
                expert.avatar_emoji,
                expert.color,
                expert.specialty,
                expert.id
            ))
            
            conn.commit()
            return expert
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Ошибка при обновлении эксперта: {str(e)}")
        finally:
            conn.close()
    
    def delete_expert(self, expert_id: str) -> None:
        """
        Удаление эксперта.
        
        Args:
            expert_id: ID эксперта
            
        Raises:
            DatabaseError: При ошибке работы с БД
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM experts WHERE id = ?", (expert_id,))
            conn.commit()
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Ошибка при удалении эксперта: {str(e)}")
        finally:
            conn.close()
    
    def _row_to_expert(self, row: sqlite3.Row) -> Expert:
        """Преобразование строки БД в объект Expert."""
        return Expert(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            avatar_emoji=row["avatar_emoji"],
            color=row["color"],
            specialty=row["specialty"]
        )

