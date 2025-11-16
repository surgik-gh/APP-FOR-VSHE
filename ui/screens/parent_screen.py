"""
Экран для родителя.
"""
import flet as ft
from typing import TYPE_CHECKING
from core.config import Config
from auth.models import UserRole
from auth.repository import UserRepository
from lessons.repository import LessonRepository
from gamification.repository import GamificationRepository

if TYPE_CHECKING:
    from ui.app import VSHEApp


class ParentScreen:
    """Экран для родителя."""
    
    def __init__(self, app: "VSHEApp"):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
        """
        self.app = app
        self.user_repo = UserRepository()
        self.lesson_repo = LessonRepository()
        self.gamification_repo = GamificationRepository()
        self.children = []
        self._load_children()
    
    def _load_children(self) -> None:
        """Загрузка списка детей родителя."""
        if self.app.current_user and self.app.current_user.id:
            self.children = self.user_repo.get_students_by_parent(self.app.current_user.id)
    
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
                                "Панель родителя",
                                size=24,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            ft.Text(
                                f"Детей: {len(self.children)}",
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
        return ft.Container(
            content=ft.Column(
                controls=[
                    self._build_back_button(),
                    self._build_children_section(),
                ],
                spacing=20,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _build_back_button(self) -> ft.Container:
        """Построение кнопки возврата на главную."""
        return ft.Container(
            content=ft.ElevatedButton(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.icons.HOME, size=24),
                        ft.Text("На главную", size=16, weight=ft.FontWeight.BOLD),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10,
                ),
                style=ft.ButtonStyle(
                    color=ft.colors.WHITE,
                    bgcolor=Config.COLORS["primary"],
                    padding=ft.padding.symmetric(horizontal=30, vertical=15),
                ),
                on_click=self._on_back_to_main_click,
            ),
            alignment=ft.alignment.center,
        )
    
    def _on_back_to_main_click(self, e: ft.ControlEvent) -> None:
        """Обработчик нажатия кнопки 'На главную'."""
        self.app.show_main_screen(None)
    
    
    def _build_children_section(self) -> ft.Container:
        """Построение секции детей."""
        controls_list = [
            ft.Row(
                controls=[
                    ft.Text(
                        "Дети",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                        expand=True,
                    ),
                    ft.ElevatedButton(
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.icons.PERSON_ADD, size=20),
                                ft.Text("Прикрепить ребенка", size=14, weight=ft.FontWeight.BOLD),
                            ],
                            spacing=8,
                        ),
                        style=ft.ButtonStyle(
                            color=ft.colors.WHITE,
                            bgcolor=Config.COLORS["primary"],
                            padding=ft.padding.symmetric(horizontal=15, vertical=10),
                        ),
                        on_click=self._on_attach_child_click,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
        ]
        
        if not self.children:
            controls_list.append(
                ft.Container(
                    content=ft.Text(
                        "У вас пока нет прикрепленных детей.\nНажмите 'Прикрепить ребенка', чтобы добавить.",
                        size=16,
                        color=Config.COLORS["dark"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                    padding=ft.padding.all(40),
                    alignment=ft.alignment.center,
                )
            )
        else:
            children_cards = []
            for child in self.children:
                # Получаем статистику ребенка
                lessons = self.lesson_repo.get_user_lessons(child.id)
                completed_lessons = [l for l in lessons if l.status.value == "completed"]
                achievements = self.gamification_repo.get_user_achievements(child.id)
                
                children_cards.append(
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Column(
                                            controls=[
                                                ft.Text(
                                                    child.full_name or child.username,
                                                    size=18,
                                                    weight=ft.FontWeight.BOLD,
                                                    color=Config.COLORS["dark"],
                                                ),
                                                ft.Text(
                                                    f"Уроков завершено: {len(completed_lessons)} из {len(lessons)}",
                                                    size=14,
                                                    color=Config.COLORS["dark"],
                                                ),
                                                ft.Text(
                                                    f"Достижений: {len(achievements)}",
                                                    size=14,
                                                    color=Config.COLORS["dark"],
                                                ),
                                            ],
                                            spacing=5,
                                            expand=True,
                                        ),
                                        ft.IconButton(
                                            icon=ft.icons.VISIBILITY,
                                            tooltip="Просмотр прогресса",
                                            on_click=lambda e, c=child: self._on_view_child_progress(c),
                                        ),
                                        ft.IconButton(
                                            icon=ft.icons.DELETE,
                                            tooltip="Открепить ребенка",
                                            icon_color=Config.COLORS["error"],
                                            on_click=lambda e, c=child: self._on_detach_child(c),
                                        ),
                                    ],
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                ),
                                ft.Divider(),
                                ft.Row(
                                    controls=[
                                        ft.Container(
                                            content=ft.Column(
                                                controls=[
                                                    ft.Text("LessonCoin", size=12, color=Config.COLORS["dark"]),
                                                    ft.Text(str(child.lesson_coins), size=18, weight=ft.FontWeight.BOLD, color=Config.COLORS["success"]),
                                                ],
                                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                                spacing=5,
                                            ),
                                            expand=True,
                                        ),
                                        ft.Container(
                                            content=ft.Column(
                                                controls=[
                                                    ft.Text("Рейтинг", size=12, color=Config.COLORS["dark"]),
                                                    ft.Text(str(child.rating_points), size=18, weight=ft.FontWeight.BOLD, color=Config.COLORS["primary"]),
                                                ],
                                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                                spacing=5,
                                            ),
                                            expand=True,
                                        ),
                                    ],
                                ),
                            ],
                            spacing=10,
                        ),
                        padding=ft.padding.all(15),
                        border_radius=10,
                        bgcolor=Config.COLORS["light"],
                        border=ft.border.all(1, Config.COLORS["primary"]),
                    )
                )
            
            controls_list.append(
                ft.Column(
                    controls=children_cards,
                    spacing=10,
                )
            )
        
        return ft.Container(
            content=ft.Column(
                controls=controls_list,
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
        self.app.show_welcome_screen()
    
    def _on_teacher_lessons_click(self, e: ft.ControlEvent) -> None:
        """Обработчик нажатия на кнопку 'Уроки от учителя'."""
        if not self.children:
            self.app.page.snack_bar = ft.SnackBar(
                content=ft.Text("Сначала прикрепите ребенка"),
                bgcolor=Config.COLORS["error"],
            )
            self.app.page.snack_bar.open = True
            self.app.page.update()
            return
        
        # Показываем экран уроков от учителя для родителя
        from ui.screens.parent_teacher_lessons_screen import ParentTeacherLessonsScreen
        parent_lessons = ParentTeacherLessonsScreen(self.app, self.children)
        self.app.page.clean()
        self.app.page.add(parent_lessons.build())
        self.app.page.update()
    
    def _on_attach_child_click(self, e: ft.ControlEvent) -> None:
        """Обработчик нажатия на кнопку 'Прикрепить ребенка'."""
        self._show_attach_child_dialog()
    
    def _show_attach_child_dialog(self) -> None:
        """Показать диалог прикрепления ребенка."""
        username_field = ft.TextField(
            label="Имя пользователя ребенка",
            hint_text="Введите имя пользователя",
            expand=True,
        )
        
        def attach_child(e: ft.ControlEvent) -> None:
            username = username_field.value.strip()
            if not username:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Введите имя пользователя"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            # Находим ребенка
            child = self.user_repo.get_user_by_username(username)
            if not child:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Ребенок не найден"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            if child.role != UserRole.STUDENT:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Пользователь не является учеником"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            # Прикрепляем к родителю
            if self.app.current_user and self.app.current_user.id:
                child.parent_id = self.app.current_user.id
                self.user_repo.update_user(child)
                
                dialog.open = False
                self.app.page.update()
                
                self._load_children()
                self.app.page.clean()
                self.app.page.add(self.build())
                self.app.page.update()
                
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Ребенок {child.username} успешно прикреплен"),
                    bgcolor=Config.COLORS["success"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            dialog.open = False
            self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Прикрепить ребенка"),
            content=ft.Container(
                content=username_field,
                width=400,
                padding=ft.padding.all(20),
            ),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Прикрепить", on_click=attach_child),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_view_child_progress(self, child) -> None:
        """Просмотр прогресса ребенка."""
        # Получаем полную статистику
        lessons = self.lesson_repo.get_user_lessons(child.id)
        completed_lessons = [l for l in lessons if l.status.value == "completed"]
        achievements = self.gamification_repo.get_user_achievements(child.id)
        
        # Подсчитываем правильные ответы в викторинах
        total_questions = 0
        correct_answers = 0
        for lesson in completed_lessons:
            if lesson.quiz:
                for question in lesson.quiz.questions:
                    total_questions += 1
                    if question.is_correct():
                        correct_answers += 1
        
        progress_text = f"""
Имя: {child.full_name or child.username}
Уроков всего: {len(lessons)}
Уроков завершено: {len(completed_lessons)}
Вопросов в викторинах: {total_questions}
Правильных ответов: {correct_answers}
Достижений: {len(achievements)}
LessonCoin: {child.lesson_coins}
Рейтинг: {child.rating_points}
        """.strip()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Прогресс ребенка"),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(progress_text, size=14),
                        ft.Divider(),
                        ft.Text("Последние уроки:", size=14, weight=ft.FontWeight.BOLD),
                        ft.Column(
                            controls=[
                                ft.Text(f"• {l.expert_id} - {l.created_at.strftime('%d.%m.%Y') if l.created_at else 'Дата неизвестна'}", size=12)
                                for l in lessons[:5]
                            ],
                            spacing=5,
                        ) if lessons else ft.Container(
                            content=ft.Text("Нет уроков", size=12, italic=True),
                        ),
                    ],
                    spacing=10,
                ),
                padding=ft.padding.all(20),
                width=500,
            ),
            actions=[
                ft.TextButton("Закрыть", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_detach_child(self, child) -> None:
        """Открепить ребенка."""
        def confirm_detach(e: ft.ControlEvent) -> None:
            child.parent_id = None
            self.user_repo.update_user(child)
            
            dialog.open = False
            self.app.page.update()
            
            self._load_children()
            self.app.page.clean()
            self.app.page.add(self.build())
            self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Открепить ребенка"),
            content=ft.Text(f"Вы уверены, что хотите открепить {child.full_name or child.username}?"),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Открепить", on_click=confirm_detach, style=ft.ButtonStyle(color=Config.COLORS["error"])),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()

