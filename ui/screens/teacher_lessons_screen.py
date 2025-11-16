"""
Экран уроков от учителя для ученика.
"""
import flet as ft
from typing import TYPE_CHECKING
from core.config import Config
from lessons.repository import LessonRepository
from experts.repository import ExpertRepository
from experts.models import DEFAULT_EXPERTS

if TYPE_CHECKING:
    from ui.app import VSHEApp


class TeacherLessonsScreen:
    """Экран уроков от учителя для ученика."""
    
    def __init__(self, app: "VSHEApp"):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
        """
        self.app = app
        self.lesson_repo = LessonRepository()
        self.expert_repo = ExpertRepository()
        self.lessons = []
        self._load_lessons()
    
    def _load_lessons(self) -> None:
        """Загрузка уроков от учителя."""
        if self.app.current_user and self.app.current_user.id:
            self.lessons = self.lesson_repo.get_teacher_lessons_for_student(self.app.current_user.id)
    
    def build(self) -> ft.Container:
        """
        Построение UI экрана.
        
        Returns:
            Контейнер с содержимым экрана
        """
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
    
    def _build_header(self) -> ft.Container:
        """Построение заголовка."""
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.icons.ARROW_BACK,
                        on_click=self._on_back_click,
                        tooltip="Назад",
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                "Уроки от учителя",
                                size=24,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            ft.Text(
                                f"Уроков: {len(self.lessons)}",
                                size=14,
                                color=Config.COLORS["dark"],
                            ),
                        ],
                        spacing=0,
                    ),
                    ft.Container(expand=True),
                    ft.IconButton(
                        icon=ft.icons.PERSON,
                        on_click=lambda _: self.app.show_profile_screen(),
                        tooltip="Профиль",
                    ),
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
        if not self.lessons:
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Container(
                            content=ft.Text(
                                "У вас пока нет уроков от учителя.",
                                size=18,
                                color=Config.COLORS["dark"],
                                text_align=ft.TextAlign.CENTER,
                            ),
                            padding=ft.padding.all(40),
                            alignment=ft.alignment.center,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                padding=ft.padding.all(30),
                expand=True,
            )
        
        lesson_cards = []
        for lesson in self.lessons:
            # Получаем эксперта
            expert = self.expert_repo.get_expert(lesson.expert_id)
            if not expert:
                expert = next((e for e in DEFAULT_EXPERTS if e.id == lesson.expert_id), None)
            
            expert_name = expert.name if expert else lesson.expert_id
            expert_emoji = expert.avatar_emoji if expert else "👤"
            
            status_color = Config.COLORS["success"] if lesson.status.value == "completed" else Config.COLORS["primary"]
            status_text = "Завершен" if lesson.status.value == "completed" else "В процессе"
            
            lesson_cards.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(expert_emoji, size=32),
                                    ft.Column(
                                        controls=[
                                            ft.Text(
                                                f"Урок: {lesson.input_text[:50]}{'...' if len(lesson.input_text) > 50 else ''}",
                                                size=16,
                                                weight=ft.FontWeight.BOLD,
                                                color=Config.COLORS["dark"],
                                            ),
                                            ft.Text(
                                                f"Эксперт: {expert_name}",
                                                size=14,
                                                color=Config.COLORS["dark"],
                                            ),
                                            ft.Text(
                                                f"Статус: {status_text}",
                                                size=12,
                                                color=status_color,
                                                weight=ft.FontWeight.BOLD,
                                            ),
                                        ],
                                        spacing=5,
                                        expand=True,
                                    ),
                                    ft.ElevatedButton(
                                        "Открыть",
                                        icon=ft.icons.OPEN_IN_NEW,
                                        on_click=lambda e, l=lesson: self._on_open_lesson(l),
                                        style=ft.ButtonStyle(
                                            color=ft.colors.WHITE,
                                            bgcolor=Config.COLORS["primary"],
                                        ),
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                        ],
                        spacing=10,
                    ),
                    padding=ft.padding.all(15),
                    border_radius=10,
                    bgcolor=ft.colors.WHITE,
                    border=ft.border.all(1, Config.COLORS["primary"]),
                    shadow=ft.BoxShadow(
                        spread_radius=1,
                        blur_radius=5,
                        color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                        offset=ft.Offset(0, 2),
                    ),
                )
            )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Мои уроки от учителя",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                    ),
                    ft.Column(
                        controls=lesson_cards,
                        spacing=10,
                    ),
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _on_back_click(self, e: ft.ControlEvent) -> None:
        """Обработчик нажатия кнопки назад."""
        self.app.show_main_screen(self.app.current_expert)
    
    def _on_open_lesson(self, lesson) -> None:
        """Открыть урок - перейти к экрану ввода урока с предзаполненной темой."""
        # Если урок уже создан (есть content), показываем его
        if lesson.content:
            self.app.show_lesson_screen(lesson.id)
        else:
            # Если урок еще не создан, открываем экран ввода с предзаполненной темой
            self.app.show_lesson_input_screen(lesson.expert_id, lesson.input_text)

