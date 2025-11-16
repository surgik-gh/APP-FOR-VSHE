"""
Экран уроков от учителя для родителя.
"""
import flet as ft
from typing import TYPE_CHECKING, List
from core.config import Config
from lessons.repository import LessonRepository
from experts.repository import ExpertRepository
from experts.models import DEFAULT_EXPERTS
from auth.models import User

if TYPE_CHECKING:
    from ui.app import VSHEApp


class ParentTeacherLessonsScreen:
    """Экран уроков от учителя для родителя."""
    
    def __init__(self, app: "VSHEApp", children: List[User]):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
            children: Список детей родителя
        """
        self.app = app
        self.children = children
        self.lesson_repo = LessonRepository()
        self.expert_repo = ExpertRepository()
        self.selected_child = children[0] if children else None
        self._load_lessons()
    
    def _load_lessons(self) -> None:
        """Загрузка уроков от учителя для выбранного ребенка."""
        if self.selected_child and self.selected_child.id:
            self.lessons = self.lesson_repo.get_teacher_lessons_for_student(self.selected_child.id)
        else:
            self.lessons = []
    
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
        child_dropdown = None
        if len(self.children) > 1:
            child_dropdown = ft.Dropdown(
                label="Выберите ребенка",
                options=[ft.dropdown.Option(c.id, c.full_name or c.username) for c in self.children],
                value=self.selected_child.id if self.selected_child else None,
                on_change=self._on_child_change,
                width=300,
            )
        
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
                            *([child_dropdown] if child_dropdown else []),
                        ],
                        spacing=10,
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
    
    def _on_child_change(self, e: ft.ControlEvent) -> None:
        """Обработчик смены выбранного ребенка."""
        child_id = int(e.control.value)
        self.selected_child = next((c for c in self.children if c.id == child_id), None)
        self._load_lessons()
        self.app.page.clean()
        self.app.page.add(self.build())
        self.app.page.update()
    
    def _build_content(self) -> ft.Container:
        """Построение основного содержимого."""
        if not self.selected_child:
            return ft.Container(
                content=ft.Text(
                    "Выберите ребенка",
                    size=18,
                    color=Config.COLORS["dark"],
                    text_align=ft.TextAlign.CENTER,
                ),
                padding=ft.padding.all(40),
                alignment=ft.alignment.center,
                expand=True,
            )
        
        if not self.lessons:
            return ft.Container(
                content=ft.Text(
                    f"У {self.selected_child.full_name or self.selected_child.username} пока нет уроков от учителя.",
                    size=18,
                    color=Config.COLORS["dark"],
                    text_align=ft.TextAlign.CENTER,
                ),
                padding=ft.padding.all(40),
                alignment=ft.alignment.center,
                expand=True,
            )
        
        # Разделяем уроки на завершенные и незавершенные
        completed_lessons = [l for l in self.lessons if l.status.value == "completed"]
        in_progress_lessons = [l for l in self.lessons if l.status.value != "completed"]
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    self._build_lessons_section("Завершенные уроки", completed_lessons, Config.COLORS["success"]),
                    self._build_lessons_section("Уроки в процессе", in_progress_lessons, Config.COLORS["primary"]),
                ],
                spacing=20,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _build_lessons_section(self, title: str, lessons: List, color: str) -> ft.Container:
        """Построение секции уроков."""
        if not lessons:
            return ft.Container()
        
        lesson_cards = []
        for lesson in lessons:
            # Получаем эксперта
            expert = self.expert_repo.get_expert(lesson.expert_id)
            if not expert:
                expert = next((e for e in DEFAULT_EXPERTS if e.id == lesson.expert_id), None)
            
            expert_name = expert.name if expert else lesson.expert_id
            expert_emoji = expert.avatar_emoji if expert else "👤"
            
            status_text = "Завершен" if lesson.status.value == "completed" else "В процессе"
            
            lesson_cards.append(
                ft.Container(
                    content=ft.Row(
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
                                        color=color,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                ],
                                spacing=5,
                                expand=True,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.START,
                    ),
                    padding=ft.padding.all(15),
                    border_radius=10,
                    bgcolor=ft.colors.WHITE,
                    border=ft.border.all(1, color),
                )
            )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        title,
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
            ),
            padding=ft.padding.all(20),
            border_radius=15,
            bgcolor=ft.colors.WHITE,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=10,
                color=ft.colors.with_opacity(0.1, ft.colors.BLACK),
                offset=ft.Offset(0, 3),
            ),
        )
    
    def _on_back_click(self, e: ft.ControlEvent) -> None:
        """Обработчик нажатия кнопки назад."""
        self.app.show_parent_screen()

