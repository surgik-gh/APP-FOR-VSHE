"""
Репозиторий для работы с пользователями в базе данных.
"""
import sqlite3
import hashlib
from typing import Optional, List
from datetime import datetime
from core.config import Config
from core.exceptions import DatabaseError, ValidationError
from auth.models import User, UserRole


class UserRepository:
    """Репозиторий для работы с пользователями."""
    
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
        """Инициализация структуры базы данных."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Таблица пользователей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                full_name TEXT,
                email TEXT,
                lesson_coins INTEGER DEFAULT 100,
                rating_points INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                parent_id INTEGER,
                teacher_id INTEGER,
                class_number INTEGER,
                age INTEGER,
                favorite_subject TEXT,
                avatar_path TEXT,
                FOREIGN KEY (parent_id) REFERENCES users(id),
                FOREIGN KEY (teacher_id) REFERENCES users(id)
            )
        """)
        
        # Добавляем новые колонки, если их еще нет (для существующих БД)
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN class_number INTEGER")
        except sqlite3.OperationalError:
            pass  # Колонка уже существует
        
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN age INTEGER")
        except sqlite3.OperationalError:
            pass  # Колонка уже существует
        
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN favorite_subject TEXT")
        except sqlite3.OperationalError:
            pass  # Колонка уже существует
        
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN avatar_path TEXT")
        except sqlite3.OperationalError:
            pass  # Колонка уже существует
        
        # Создание администратора по умолчанию
        admin_username = "123456789ad"
        admin_exists = cursor.execute(
            "SELECT id FROM users WHERE username = ?", (admin_username,)
        ).fetchone()
        
        if not admin_exists:
            admin_password_hash = self._hash_password("123456789")
            cursor.execute("""
                INSERT INTO users (username, password_hash, role, full_name, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                admin_username,
                admin_password_hash,
                UserRole.ADMIN.value,
                "Администратор",
                datetime.now().isoformat()
            ))
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def _hash_password(password: str) -> str:
        """
        Хеширование пароля.
        
        Args:
            password: Пароль в открытом виде
            
        Returns:
            Хеш пароля
        """
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(self, username: str, password: str, role: UserRole, 
                   full_name: Optional[str] = None, email: Optional[str] = None,
                   parent_id: Optional[int] = None, teacher_id: Optional[int] = None,
                   class_number: Optional[int] = None, age: Optional[int] = None,
                   favorite_subject: Optional[str] = None, avatar_path: Optional[str] = None) -> User:
        """
        Создание нового пользователя.
        
        Args:
            username: Имя пользователя
            password: Пароль
            role: Роль пользователя
            full_name: Полное имя
            email: Email
            parent_id: ID родителя (для учеников)
            teacher_id: ID учителя (для учеников)
            class_number: Класс (для учеников)
            age: Возраст (для учеников)
            favorite_subject: Любимый предмет (для учеников)
            avatar_path: Путь к аватарке профиля
            
        Returns:
            Созданный пользователь
            
        Raises:
            ValidationError: Если пользователь с таким username уже существует
            DatabaseError: При ошибке работы с БД
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Проверка на существование пользователя
            existing = cursor.execute(
                "SELECT id FROM users WHERE username = ?", (username,)
            ).fetchone()
            
            if existing:
                raise ValidationError(f"Пользователь с именем '{username}' уже существует")
            
            password_hash = self._hash_password(password)
            created_at = datetime.now()
            
            cursor.execute("""
                INSERT INTO users (username, password_hash, role, full_name, email, 
                                 created_at, parent_id, teacher_id, class_number, age, favorite_subject, avatar_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                username,
                password_hash,
                role.value,
                full_name,
                email,
                created_at.isoformat(),
                parent_id,
                teacher_id,
                class_number,
                age,
                favorite_subject,
                avatar_path
            ))
            
            user_id = cursor.lastrowid
            conn.commit()
            
            return User(
                id=user_id,
                username=username,
                password_hash=password_hash,
                role=role,
                full_name=full_name,
                email=email,
                lesson_coins=100,
                rating_points=0,
                created_at=created_at,
                parent_id=parent_id,
                teacher_id=teacher_id,
                class_number=class_number,
                age=age,
                favorite_subject=favorite_subject,
                avatar_path=avatar_path
            )
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Ошибка при создании пользователя: {str(e)}")
        finally:
            conn.close()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        Получение пользователя по имени.
        
        Args:
            username: Имя пользователя
            
        Returns:
            Пользователь или None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            row = cursor.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()
            
            if not row:
                return None
            
            return self._row_to_user(row)
        finally:
            conn.close()
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Получение пользователя по ID.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Пользователь или None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            row = cursor.execute(
                "SELECT * FROM users WHERE id = ?", (user_id,)
            ).fetchone()
            
            if not row:
                return None
            
            return self._row_to_user(row)
        finally:
            conn.close()
    
    def authenticate(self, username: str, password: str) -> Optional[User]:
        """
        Аутентификация пользователя.
        
        Args:
            username: Имя пользователя
            password: Пароль
            
        Returns:
            Пользователь или None, если аутентификация не удалась
        """
        user = self.get_user_by_username(username)
        if not user:
            return None
        
        password_hash = self._hash_password(password)
        if user.password_hash != password_hash:
            return None
        
        return user
    
    def update_user(self, user: User) -> User:
        """
        Обновление данных пользователя.
        
        Args:
            user: Пользователь с обновленными данными
            
        Returns:
            Обновленный пользователь
            
        Raises:
            DatabaseError: При ошибке работы с БД
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE users 
                SET username = ?, password_hash = ?, role = ?, full_name = ?,
                    email = ?, lesson_coins = ?, rating_points = ?,
                    parent_id = ?, teacher_id = ?, class_number = ?, age = ?, favorite_subject = ?, avatar_path = ?
                WHERE id = ?
            """, (
                user.username,
                user.password_hash,
                user.role.value,
                user.full_name,
                user.email,
                user.lesson_coins,
                user.rating_points,
                user.parent_id,
                user.teacher_id,
                user.class_number,
                user.age,
                user.favorite_subject,
                user.avatar_path,
                user.id
            ))
            
            conn.commit()
            return user
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Ошибка при обновлении пользователя: {str(e)}")
        finally:
            conn.close()
    
    def get_students_by_teacher(self, teacher_id: int) -> List[User]:
        """
        Получение списка учеников учителя.
        
        Args:
            teacher_id: ID учителя
            
        Returns:
            Список учеников
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            rows = cursor.execute(
                "SELECT * FROM users WHERE teacher_id = ? AND role = ?",
                (teacher_id, UserRole.STUDENT.value)
            ).fetchall()
            
            return [self._row_to_user(row) for row in rows]
        finally:
            conn.close()
    
    def get_students_by_parent(self, parent_id: int) -> List[User]:
        """
        Получение списка детей родителя.
        
        Args:
            parent_id: ID родителя
            
        Returns:
            Список детей
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            rows = cursor.execute(
                "SELECT * FROM users WHERE parent_id = ? AND role = ?",
                (parent_id, UserRole.STUDENT.value)
            ).fetchall()
            
            return [self._row_to_user(row) for row in rows]
        finally:
            conn.close()
    
    def get_all_users(self) -> List[User]:
        """
        Получение всех пользователей.
        
        Returns:
            Список всех пользователей
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            rows = cursor.execute("SELECT * FROM users").fetchall()
            return [self._row_to_user(row) for row in rows]
        finally:
            conn.close()
    
    def _row_to_user(self, row: sqlite3.Row) -> User:
        """
        Преобразование строки БД в объект User.
        
        Args:
            row: Строка из БД
            
        Returns:
            Объект User
        """
        created_at = None
        if row["created_at"]:
            created_at = datetime.fromisoformat(row["created_at"])
        
        # Получаем новые поля с проверкой наличия (для совместимости со старыми БД)
        class_number = row["class_number"] if "class_number" in row.keys() else None
        age = row["age"] if "age" in row.keys() else None
        favorite_subject = row["favorite_subject"] if "favorite_subject" in row.keys() else None
        avatar_path = row["avatar_path"] if "avatar_path" in row.keys() else None
        
        return User(
            id=row["id"],
            username=row["username"],
            password_hash=row["password_hash"],
            role=UserRole(row["role"]),
            full_name=row["full_name"],
            email=row["email"],
            lesson_coins=row["lesson_coins"],
            rating_points=row["rating_points"],
            created_at=created_at,
            parent_id=row["parent_id"],
            teacher_id=row["teacher_id"],
            class_number=class_number,
            age=age,
            favorite_subject=favorite_subject,
            avatar_path=avatar_path
        )

