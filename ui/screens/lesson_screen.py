"""
Экран отображения урока и материала.
"""
import flet as ft
from typing import TYPE_CHECKING, Optional
from core.config import Config
from lessons.service import LessonService
from lessons.models import Lesson, LessonStatus

if TYPE_CHECKING:
    from ui.app import VSHEApp


class LessonScreen:
    """Экран урока."""
    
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
        self.lesson: Optional[Lesson] = None
        self.content_display = ft.Markdown("", expand=True)
        self.quiz_button = ft.ElevatedButton(
            "Начать викторину",
            icon=ft.icons.QUIZ,
            on_click=self._on_start_quiz,
            visible=False,
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=Config.COLORS["success"],
                padding=ft.padding.symmetric(horizontal=30, vertical=15),
            ),
        )
        self.progress_indicator = ft.ProgressRing(visible=False)
        
    def build(self) -> ft.Container:
        """
        Построение UI экрана.
        
        Returns:
            Контейнер с содержимым экрана
        """
        # Загружаем урок
        self.lesson = self.service.get_lesson(self.lesson_id)
        
        if not self.lesson:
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
                        "Урок не найден",
                        size=24,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["error"],
                    ),
                    ft.ElevatedButton(
                        "Вернуться назад",
                        on_click=lambda _: self.app.show_main_screen(self.app.current_expert),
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
                        on_click=lambda _: self.app.show_main_screen(self.app.current_expert),
                        tooltip="Назад",
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                "Урок",
                                size=24,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            ft.Text(
                                f"Создан: {self.lesson.created_at.strftime('%d.%m.%Y %H:%M') if self.lesson.created_at else 'Неизвестно'}",
                                size=12,
                                color=Config.COLORS["dark"],
                            ),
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
        # Обновляем содержимое
        self.content_display.value = self.lesson.content
        self.content_display.visible = True
        
        # Показываем кнопку викторины, если урок завершен и викторины еще нет
        if self.lesson.status == LessonStatus.IN_PROGRESS and not self.lesson.quiz:
            self.quiz_button.visible = True
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(
                                    "Материал урока",
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                    color=Config.COLORS["dark"],
                                ),
                                self.content_display,
                                ft.Row(
                                    controls=[
                                        self.quiz_button,
                                        self.progress_indicator,
                                    ],
                                    spacing=15,
                                ),
                            ],
                            spacing=15,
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
                        expand=True,
                    ),
                ],
                spacing=20,
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _on_start_quiz(self, e: ft.ControlEvent) -> None:
        """
        Обработчик начала викторины.
        
        Args:
            e: Событие клика
        """
        import threading
        
        if not self.lesson:
            return
        
        # Показываем индикатор загрузки
        self.quiz_button.disabled = True
        self.progress_indicator.visible = True
        self.app.page.update()
        
        def generate_quiz_thread():
            import asyncio
            
            async def generate_quiz_async():
                try:
                    # Генерируем викторину
                    quiz = await self.service.generate_quiz(self.lesson, num_questions=10)
                    
                    # Обновляем урок
                    self.lesson = self.service.get_lesson(self.lesson_id)
                    
                    # Переходим на экран викторины
                    self.app.show_quiz_screen(self.lesson_id)
                    
                except Exception as err:
                    # Показываем ошибку
                    self._show_quiz_error(str(err))
                finally:
                    self._reset_quiz_button()
            
            # Запускаем асинхронную функцию
            asyncio.run(generate_quiz_async())
        
        # Запускаем в отдельном потоке
        thread = threading.Thread(target=generate_quiz_thread, daemon=True)
        thread.start()
    
    def _reset_quiz_button(self) -> None:
        """Сброс состояния кнопки викторины."""
        self.quiz_button.disabled = False
        self.progress_indicator.visible = False
        self.app.page.update()
    
    def _show_quiz_error(self, message: str) -> None:
        """Показать ошибку викторины."""
        self.app.page.snack_bar = ft.SnackBar(
            content=ft.Text(f"Ошибка при создании викторины: {message}"),
            bgcolor=Config.COLORS["error"],
        )
        self.app.page.snack_bar.open = True
        self.app.page.update()

