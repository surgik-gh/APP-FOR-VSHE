"""
Экран викторины.
"""
import flet as ft
from typing import TYPE_CHECKING, Optional
from core.config import Config
from lessons.service import LessonService
from lessons.models import Quiz, QuizQuestion

if TYPE_CHECKING:
    from ui.app import VSHEApp


class QuizScreen:
    """Экран викторины."""
    
    def __init__(self, app: "VSHEApp", lesson_id: int):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
            lesson_id: ID урока
        """
        self.app = app
        self.lesson_id = lesson_id
        self.service = LessonService()
        self.lesson = self.service.get_lesson(lesson_id)
        self.quiz: Optional[Quiz] = self.lesson.quiz if self.lesson else None
        self.current_question_index = 0
        self.selected_answer: Optional[int] = None
        self.is_view_mode = False  # Режим просмотра (викторина уже завершена)
        
        # Проверяем, завершена ли викторина
        if self.quiz and self.quiz.is_completed():
            self.is_view_mode = True
        
        # UI элементы
        self.question_text = ft.Text("", size=20, weight=ft.FontWeight.BOLD)
        self.option_buttons: list[ft.ElevatedButton] = []
        self.next_button = ft.ElevatedButton(
            "Следующий вопрос",
            icon=ft.icons.ARROW_FORWARD,
            on_click=self._on_next_question,
            visible=False,
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=Config.COLORS["primary"],
            ),
        )
        self.finish_button = ft.ElevatedButton(
            "Завершить викторину",
            icon=ft.icons.CHECK_CIRCLE,
            on_click=self._on_finish_quiz,
            visible=False,
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=Config.COLORS["success"],
            ),
        )
        self.progress_text = ft.Text("", size=14, color=Config.COLORS["dark"])
        
        if self.quiz:
            self._build_question_ui()
    
    def build(self) -> ft.Container:
        """
        Построение UI экрана.
        
        Returns:
            Контейнер с содержимым экрана
        """
        if not self.quiz or not self.quiz.questions:
            return self._build_error_screen()
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    self._build_header(),
                    self._build_content(),
                ],
                spacing=0,
                expand=True,
            ),
            gradient=ft.LinearGradient(
                begin=ft.alignment.top_left,
                end=ft.alignment.bottom_right,
                colors=[
                    Config.COLORS["light"],
                    "#E8F4F8",
                ],
            ),
            expand=True,
        )
    
    def _build_error_screen(self) -> ft.Container:
        """Построение экрана ошибки."""
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Викторина не найдена",
                        size=24,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["error"],
                    ),
                    ft.ElevatedButton(
                        "Вернуться назад",
                        on_click=lambda _: self.app.show_lesson_screen(self.lesson_id),
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            expand=True,
        )
    
    def _build_header(self) -> ft.Container:
        """Построение заголовка."""
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.icons.ARROW_BACK,
                        on_click=lambda _: self.app.show_lesson_screen(self.lesson_id),
                        tooltip="Назад к уроку",
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                "Викторина",
                                size=24,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            self.progress_text,
                        ],
                        spacing=0,
                    ),
                    ft.Container(expand=True),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.padding.all(20),
            bgcolor=ft.colors.WHITE,
            border=ft.border.only(
                bottom=ft.BorderSide(1, Config.COLORS["light"])
            ),
        )
    
    def _build_content(self) -> ft.Container:
        """Построение основного содержимого."""
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                self.question_text,
                                ft.Column(
                                    controls=self.option_buttons,
                                    spacing=10,
                                ),
                                ft.Row(
                                    controls=[
                                        self.next_button,
                                        self.finish_button,
                                    ],
                                    spacing=15,
                                    wrap=True,
                                ),
                            ],
                            spacing=20,
                        ),
                        padding=ft.padding.all(30),
                        border_radius=15,
                        bgcolor=ft.colors.WHITE,
                        shadow=ft.BoxShadow(
                            spread_radius=1,
                            blur_radius=10,
                            color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                            offset=ft.Offset(0, 3),
                        ),
                    ),
                ],
                spacing=20,
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _build_question_ui(self) -> None:
        """Построение UI для текущего вопроса."""
        if not self.quiz or self.current_question_index >= len(self.quiz.questions):
            return
        
        question = self.quiz.questions[self.current_question_index]
        
        # Обновляем текст вопроса
        self.question_text.value = f"Вопрос {self.current_question_index + 1}: {question.question}"
        
        # Обновляем прогресс
        self.progress_text.value = f"Вопрос {self.current_question_index + 1} из {len(self.quiz.questions)}"
        
        # Создаем кнопки вариантов ответа
        self.option_buttons.clear()
        self.selected_answer = question.user_answer
        
        for i, option in enumerate(question.options):
            # Определяем цвет кнопки
            bgcolor = Config.COLORS["light"]
            if self.selected_answer is not None or self.is_view_mode:
                if i == question.correct_answer:
                    bgcolor = Config.COLORS["success"]
                elif i == self.selected_answer and i != question.correct_answer:
                    bgcolor = Config.COLORS["error"]
            
            button = ft.ElevatedButton(
                option,
                on_click=lambda e, idx=i: self._on_select_answer(idx),
                disabled=self.is_view_mode or self.selected_answer is not None,
                style=ft.ButtonStyle(
                    color=Config.COLORS["dark"],
                    bgcolor=bgcolor,
                    padding=ft.padding.all(15),
                ),
            )
            self.option_buttons.append(button)
        
        # Обновляем видимость кнопок навигации
        is_last_question = self.current_question_index == len(self.quiz.questions) - 1
        if self.is_view_mode:
            # В режиме просмотра всегда показываем кнопки навигации
            self.next_button.visible = not is_last_question
            self.finish_button.visible = is_last_question
            self.finish_button.text = "Вернуться к результатам"
        else:
            # В обычном режиме
            self.next_button.visible = self.selected_answer is not None and not is_last_question
            self.finish_button.visible = self.selected_answer is not None and is_last_question
    
    def _on_select_answer(self, answer_index: int) -> None:
        """
        Обработчик выбора ответа.
        
        Args:
            answer_index: Индекс выбранного ответа
        """
        if not self.quiz:
            return
        
        # Сохраняем ответ
        self.service.update_quiz_answer(
            self.quiz,
            self.current_question_index,
            answer_index
        )
        
        # Обновляем UI
        self._build_question_ui()
        self.app.page.update()
    
    def _on_next_question(self, e: ft.ControlEvent) -> None:
        """
        Обработчик перехода к следующему вопросу.
        
        Args:
            e: Событие клика
        """
        if not self.quiz:
            return
        
        if self.current_question_index < len(self.quiz.questions) - 1:
            self.current_question_index += 1
            self.selected_answer = None
            self._build_question_ui()
            self.app.page.update()
    
    def _on_finish_quiz(self, e: ft.ControlEvent) -> None:
        """
        Обработчик завершения викторины.
        
        Args:
            e: Событие клика
        """
        if not self.quiz:
            return
        
        if self.is_view_mode:
            # В режиме просмотра возвращаемся к результатам
            self.app.show_quiz_results_screen(self.lesson_id)
        else:
            # Переходим на экран результатов
            self.app.show_quiz_results_screen(self.lesson_id)

