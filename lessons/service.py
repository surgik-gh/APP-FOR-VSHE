"""
Сервис для работы с уроками.
"""
from typing import Optional
from api.deepseek_client import DeepSeekClient
from lessons.models import Lesson, LessonStatus, Quiz, QuizQuestion
from lessons.repository import LessonRepository
from core.exceptions import APIError, ValidationError


class LessonService:
    """Сервис для работы с уроками."""
    
    def __init__(self):
        """Инициализация сервиса."""
        self.repository = LessonRepository()
        self.api_client = DeepSeekClient()
    
    async def create_lesson(
        self,
        user_id: int,
        expert_id: str,
        expert_name: str,
        expert_specialty: str,
        input_text: str,
        teacher_id: Optional[int] = None
    ) -> Lesson:
        """
        Создание нового урока с генерацией контента.
        
        Args:
            user_id: ID пользователя
            expert_id: ID эксперта
            expert_name: Имя эксперта
            expert_specialty: Специализация эксперта
            input_text: Входной текст урока
            
        Returns:
            Созданный урок
            
        Raises:
            ValidationError: При невалидных данных
            APIError: При ошибке API
        """
        if not input_text or not input_text.strip():
            raise ValidationError("Input text cannot be empty")
        
        if not expert_id:
            raise ValidationError("Expert ID is required")
        
        # Генерируем контент урока через API
        try:
            content = await self.api_client.generate_lesson_content(
                lesson_input=input_text.strip(),
                expert_name=expert_name,
                expert_specialty=expert_specialty
            )
        except Exception as e:
            raise APIError(f"Failed to generate lesson content: {str(e)}")
        
        # Создаем урок
        lesson = Lesson(
            user_id=user_id,
            expert_id=expert_id,
            input_text=input_text.strip(),
            content=content,
            status=LessonStatus.IN_PROGRESS,
            teacher_id=teacher_id
        )
        
        # Сохраняем в БД
        lesson = self.repository.create_lesson(lesson)
        
        return lesson
    
    async def generate_quiz(self, lesson: Lesson, num_questions: int = 10) -> Quiz:
        """
        Генерация викторины для урока.
        
        Args:
            lesson: Урок
            num_questions: Количество вопросов (5-15)
            
        Returns:
            Сгенерированная викторина
            
        Raises:
            ValidationError: При невалидных данных
            APIError: При ошибке API
        """
        if not lesson.content:
            raise ValidationError("Lesson content is required to generate quiz")
        
        if not lesson.id:
            raise ValidationError("Lesson must be saved before generating quiz")
        
        # Генерируем викторину через API
        try:
            quiz_data = await self.api_client.generate_quiz(
                lesson_content=lesson.content,
                num_questions=num_questions
            )
        except Exception as e:
            raise APIError(f"Failed to generate quiz: {str(e)}")
        
        # Создаем объект викторины
        questions = [
            QuizQuestion(
                question=q["question"],
                options=q["options"],
                correct_answer=q["correct_answer"]
            )
            for q in quiz_data
        ]
        
        quiz = Quiz(
            lesson_id=lesson.id,
            questions=questions
        )
        
        # Сохраняем викторину
        lesson.quiz = quiz
        lesson = self.repository.update_lesson(lesson)
        
        return lesson.quiz
    
    def get_lesson(self, lesson_id: int) -> Optional[Lesson]:
        """
        Получение урока по ID.
        
        Args:
            lesson_id: ID урока
            
        Returns:
            Урок или None
        """
        return self.repository.get_lesson(lesson_id)
    
    def get_user_lessons(self, user_id: int, limit: int = 50) -> list[Lesson]:
        """
        Получение уроков пользователя.
        
        Args:
            user_id: ID пользователя
            limit: Максимальное количество уроков
            
        Returns:
            Список уроков
        """
        return self.repository.get_user_lessons(user_id, limit)
    
    def update_quiz_answer(
        self,
        quiz: Quiz,
        question_index: int,
        answer_index: int
    ) -> Quiz:
        """
        Обновление ответа на вопрос викторины.
        
        Args:
            quiz: Викторина
            question_index: Индекс вопроса
            answer_index: Индекс выбранного ответа
            
        Returns:
            Обновленная викторина
        """
        if question_index < 0 or question_index >= len(quiz.questions):
            raise ValidationError("Invalid question index")
        
        if answer_index < 0 or answer_index >= 4:
            raise ValidationError("Invalid answer index")
        
        quiz.questions[question_index].user_answer = answer_index
        
        # Сохраняем изменения
        self.repository.update_quiz_answers(quiz)
        
        return quiz
    
    def complete_lesson(self, lesson: Lesson) -> Lesson:
        """
        Завершение урока.
        
        Args:
            lesson: Урок для завершения
            
        Returns:
            Завершенный урок
        """
        from datetime import datetime
        
        lesson.status = LessonStatus.COMPLETED
        lesson.completed_at = datetime.now()
        
        return self.repository.update_lesson(lesson)

