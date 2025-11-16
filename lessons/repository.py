"""
Репозиторий для работы с уроками в базе данных.
"""
import sqlite3
import json
from typing import Optional, List
from datetime import datetime
from core.config import Config
from core.exceptions import DatabaseError
from lessons.models import Lesson, LessonStatus, Quiz, QuizQuestion


class LessonRepository:
    """Репозиторий для работы с уроками."""
    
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
        """Инициализация структуры базы данных для уроков."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Таблица уроков
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                expert_id TEXT NOT NULL,
                input_text TEXT NOT NULL,
                content TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'created',
                created_at TEXT NOT NULL,
                completed_at TEXT,
                teacher_id INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (teacher_id) REFERENCES users(id)
            )
        """)
        
        # Добавляем колонку teacher_id, если её нет (для существующих БД)
        try:
            cursor.execute("ALTER TABLE lessons ADD COLUMN teacher_id INTEGER")
        except sqlite3.OperationalError:
            # Колонка уже существует
            pass
        
        # Таблица викторин
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lesson_id INTEGER NOT NULL,
                questions_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                coins_awarded INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE
            )
        """)
        
        # Добавляем колонку coins_awarded, если её нет (для существующих БД)
        try:
            cursor.execute("ALTER TABLE quizzes ADD COLUMN coins_awarded INTEGER NOT NULL DEFAULT 0")
        except sqlite3.OperationalError:
            # Колонка уже существует
            pass
        
        conn.commit()
        conn.close()
    
    def create_lesson(self, lesson: Lesson) -> Lesson:
        """
        Создание нового урока.
        
        Args:
            lesson: Урок для создания
            
        Returns:
            Созданный урок с ID
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            created_at = lesson.created_at or datetime.now()
            
            cursor.execute("""
                INSERT INTO lessons (user_id, expert_id, input_text, content, status, created_at, teacher_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                lesson.user_id,
                lesson.expert_id,
                lesson.input_text,
                lesson.content,
                lesson.status.value,
                created_at.isoformat(),
                lesson.teacher_id
            ))
            
            lesson.id = cursor.lastrowid
            lesson.created_at = created_at
            
            # Сохраняем викторину, если она есть
            if lesson.quiz:
                self._save_quiz(cursor, lesson.quiz, lesson.id)
            
            conn.commit()
            return lesson
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Error creating lesson: {str(e)}")
        finally:
            conn.close()
    
    def _save_quiz(self, cursor: sqlite3.Cursor, quiz: Quiz, lesson_id: int) -> None:
        """
        Сохранение викторины.
        
        Args:
            cursor: Курсор БД
            quiz: Викторина для сохранения
            lesson_id: ID урока
        """
        questions_json = json.dumps([q.to_dict() for q in quiz.questions])
        created_at = quiz.created_at or datetime.now()
        
        cursor.execute("""
            INSERT INTO quizzes (lesson_id, questions_json, created_at, coins_awarded)
            VALUES (?, ?, ?, ?)
        """, (
            lesson_id,
            questions_json,
            created_at.isoformat(),
            1 if quiz.coins_awarded else 0
        ))
        
        quiz.id = cursor.lastrowid
        quiz.lesson_id = lesson_id
        quiz.created_at = created_at
    
    def get_lesson(self, lesson_id: int) -> Optional[Lesson]:
        """
        Получение урока по ID.
        
        Args:
            lesson_id: ID урока
            
        Returns:
            Урок или None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM lessons WHERE id = ?
            """, (lesson_id,))
            
            row = cursor.fetchone()
            if not row:
                return None
            
            lesson = self._row_to_lesson(dict(row))
            
            # Загружаем викторину
            lesson.quiz = self._load_quiz(cursor, lesson_id)
            
            return lesson
        finally:
            conn.close()
    
    def _load_quiz(self, cursor: sqlite3.Cursor, lesson_id: int) -> Optional[Quiz]:
        """
        Загрузка викторины для урока.
        
        Args:
            cursor: Курсор БД
            lesson_id: ID урока
            
        Returns:
            Викторина или None
        """
        cursor.execute("""
            SELECT * FROM quizzes WHERE lesson_id = ? LIMIT 1
        """, (lesson_id,))
        
        row = cursor.fetchone()
        if not row:
            return None
        
        data = dict(row)
        questions_data = json.loads(data["questions_json"])
        questions = [QuizQuestion.from_dict(q) for q in questions_data]
        
        created_at = None
        if data.get("created_at"):
            created_at = datetime.fromisoformat(data["created_at"])
        
        coins_awarded = bool(data.get("coins_awarded", 0))
        
        return Quiz(
            id=data["id"],
            lesson_id=lesson_id,
            questions=questions,
            created_at=created_at,
            coins_awarded=coins_awarded
        )
    
    def _row_to_lesson(self, row: dict) -> Lesson:
        """Преобразование строки БД в объект Lesson."""
        return Lesson.from_dict(row)
    
    def get_user_lessons(self, user_id: int, limit: int = 50) -> List[Lesson]:
        """
        Получение уроков пользователя.
        
        Args:
            user_id: ID пользователя
            limit: Максимальное количество уроков
            
        Returns:
            Список уроков
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM lessons 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (user_id, limit))
            
            lessons = []
            for row in cursor.fetchall():
                lesson = self._row_to_lesson(dict(row))
                lesson.quiz = self._load_quiz(cursor, lesson.id)
                lessons.append(lesson)
            
            return lessons
        finally:
            conn.close()
    
    def get_teacher_lessons_for_student(self, student_id: int, limit: int = 50) -> List[Lesson]:
        """
        Получение уроков от учителя для ученика.
        
        Args:
            student_id: ID ученика
            limit: Максимальное количество уроков
            
        Returns:
            Список уроков от учителя
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM lessons 
                WHERE user_id = ? AND teacher_id IS NOT NULL
                ORDER BY created_at DESC 
                LIMIT ?
            """, (student_id, limit))
            
            lessons = []
            for row in cursor.fetchall():
                lesson = self._row_to_lesson(dict(row))
                lesson.quiz = self._load_quiz(cursor, lesson.id)
                lessons.append(lesson)
            
            return lessons
        finally:
            conn.close()
    
    def update_lesson(self, lesson: Lesson) -> Lesson:
        """
        Обновление урока.
        
        Args:
            lesson: Урок для обновления
            
        Returns:
            Обновленный урок
        """
        if not lesson.id:
            raise ValueError("Lesson must have id to update")
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            completed_at = lesson.completed_at.isoformat() if lesson.completed_at else None
            
            cursor.execute("""
                UPDATE lessons 
                SET content = ?, status = ?, completed_at = ?
                WHERE id = ?
            """, (
                lesson.content,
                lesson.status.value,
                completed_at,
                lesson.id
            ))
            
            # Обновляем викторину, если она есть
            if lesson.quiz:
                if lesson.quiz.id:
                    # Обновляем существующую викторину
                    questions_json = json.dumps([q.to_dict() for q in lesson.quiz.questions])
                    cursor.execute("""
                        UPDATE quizzes 
                        SET questions_json = ?, coins_awarded = ?
                        WHERE id = ?
                    """, (questions_json, 1 if lesson.quiz.coins_awarded else 0, lesson.quiz.id))
                else:
                    # Создаем новую викторину
                    self._save_quiz(cursor, lesson.quiz, lesson.id)
            
            conn.commit()
            return lesson
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Error updating lesson: {str(e)}")
        finally:
            conn.close()
    
    def update_quiz_answers(self, quiz: Quiz) -> Quiz:
        """
        Обновление ответов в викторине.
        
        Args:
            quiz: Викторина с обновленными ответами
            
        Returns:
            Обновленная викторина
        """
        if not quiz.id:
            raise ValueError("Quiz must have id to update")
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            questions_json = json.dumps([q.to_dict() for q in quiz.questions])
            cursor.execute("""
                UPDATE quizzes 
                SET questions_json = ?, coins_awarded = ?
                WHERE id = ?
            """, (questions_json, 1 if quiz.coins_awarded else 0, quiz.id))
            
            conn.commit()
            return quiz
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Error updating quiz: {str(e)}")
        finally:
            conn.close()

