"""
Модели для уроков и викторин.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


class LessonStatus(str, Enum):
    """Статусы урока."""
    CREATED = "created"  # Создан
    IN_PROGRESS = "in_progress"  # В процессе
    COMPLETED = "completed"  # Завершен


@dataclass
class QuizQuestion:
    """Модель вопроса викторины."""
    question: str
    options: List[str]
    correct_answer: int  # Индекс правильного ответа (0-3)
    user_answer: Optional[int] = None  # Ответ пользователя
    
    def is_correct(self) -> bool:
        """Проверка правильности ответа."""
        if self.user_answer is None:
            return False
        return self.user_answer == self.correct_answer
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь."""
        return {
            "question": self.question,
            "options": self.options,
            "correct_answer": self.correct_answer,
            "user_answer": self.user_answer
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "QuizQuestion":
        """Создание из словаря."""
        return cls(
            question=data["question"],
            options=data["options"],
            correct_answer=data["correct_answer"],
            user_answer=data.get("user_answer")
        )


@dataclass
class Quiz:
    """Модель викторины."""
    id: Optional[int] = None
    lesson_id: Optional[int] = None
    questions: List[QuizQuestion] = field(default_factory=list)
    created_at: Optional[datetime] = None
    coins_awarded: bool = False  # Флаг, были ли начислены монеты за викторину
    
    def get_score(self) -> tuple[int, int]:
        """
        Получение счета викторины.
        
        Returns:
            Кортеж (правильные ответы, всего вопросов)
        """
        if not self.questions:
            return (0, 0)
        
        correct = sum(1 for q in self.questions if q.is_correct())
        total = len(self.questions)
        return (correct, total)
    
    def is_completed(self) -> bool:
        """Проверка завершенности викторины."""
        if not self.questions:
            return False
        return all(q.user_answer is not None for q in self.questions)
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь."""
        return {
            "id": self.id,
            "lesson_id": self.lesson_id,
            "questions": [q.to_dict() for q in self.questions],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "coins_awarded": self.coins_awarded
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Quiz":
        """Создание из словаря."""
        questions = [
            QuizQuestion.from_dict(q) for q in data.get("questions", [])
        ]
        created_at = None
        if data.get("created_at"):
            created_at = datetime.fromisoformat(data["created_at"])
        
        return cls(
            id=data.get("id"),
            lesson_id=data.get("lesson_id"),
            questions=questions,
            created_at=created_at,
            coins_awarded=data.get("coins_awarded", False)
        )


@dataclass
class Lesson:
    """Модель урока."""
    id: Optional[int] = None
    user_id: int = 0
    expert_id: str = ""
    input_text: str = ""  # Исходный ввод пользователя
    content: str = ""  # Сгенерированный материал
    status: LessonStatus = LessonStatus.CREATED
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    quiz: Optional[Quiz] = None
    teacher_id: Optional[int] = None  # ID учителя, создавшего урок (если урок от учителя)
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь для хранения в БД."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "expert_id": self.expert_id,
            "input_text": self.input_text,
            "content": self.content,
            "status": self.status.value,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "teacher_id": self.teacher_id,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Lesson":
        """Создание из словаря БД."""
        created_at = None
        if data.get("created_at"):
            created_at = datetime.fromisoformat(data["created_at"])
        
        completed_at = None
        if data.get("completed_at"):
            completed_at = datetime.fromisoformat(data["completed_at"])
        
        return cls(
            id=data.get("id"),
            user_id=data["user_id"],
            expert_id=data["expert_id"],
            input_text=data.get("input_text", ""),
            content=data.get("content", ""),
            status=LessonStatus(data.get("status", LessonStatus.CREATED.value)),
            created_at=created_at,
            completed_at=completed_at,
            teacher_id=data.get("teacher_id")
        )

