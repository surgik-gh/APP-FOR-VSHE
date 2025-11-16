"""
Экран для учителя.
"""
import flet as ft
from typing import TYPE_CHECKING
from core.config import Config
from auth.models import UserRole
from auth.repository import UserRepository
from lessons.repository import LessonRepository
from experts.models import DEFAULT_EXPERTS

if TYPE_CHECKING:
    from ui.app import VSHEApp


class TeacherScreen:
    """Экран для учителя."""
    
    def __init__(self, app: "VSHEApp"):
        """
        Инициализация экрана.
        
        Args:
            app: Экземпляр главного приложения
        """
        self.app = app
        self.user_repo = UserRepository()
        self.lesson_repo = LessonRepository()
        self.students = []
        self._load_students()
    
    def _load_students(self) -> None:
        """Загрузка списка учеников учителя."""
        if self.app.current_user and self.app.current_user.id:
            self.students = self.user_repo.get_students_by_teacher(self.app.current_user.id)
    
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
                                "Панель учителя",
                                size=24,
                                weight=ft.FontWeight.BOLD,
                                color=Config.COLORS["dark"],
                            ),
                            ft.Text(
                                f"Учеников: {len(self.students)}",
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
                    self._build_actions_section(),
                    self._build_students_section(),
                ],
                spacing=20,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )
    
    def _build_actions_section(self) -> ft.Container:
        """Построение секции действий."""
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Действия",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                    ),
                    ft.Row(
                        controls=[
                            ft.ElevatedButton(
                                content=ft.Column(
                                    controls=[
                                        ft.Icon(ft.icons.PERSON_ADD, size=40),
                                        ft.Text("Прикрепить\nученика", size=16, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                                    ],
                                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                    spacing=10,
                                    alignment=ft.MainAxisAlignment.CENTER,
                                ),
                                style=ft.ButtonStyle(
                                    color=ft.colors.WHITE,
                                    bgcolor=Config.COLORS["primary"],
                                    padding=ft.padding.all(20),
                                ),
                                width=200,
                                height=120,
                                on_click=self._on_attach_student_click,
                            ),
                            ft.ElevatedButton(
                                content=ft.Column(
                                    controls=[
                                        ft.Icon(ft.icons.BOOK, size=40),
                                        ft.Text("Создать урок", size=16, weight=ft.FontWeight.BOLD),
                                    ],
                                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                    spacing=10,
                                ),
                                style=ft.ButtonStyle(
                                    color=ft.colors.WHITE,
                                    bgcolor=Config.COLORS["secondary"],
                                    padding=ft.padding.all(20),
                                ),
                                width=200,
                                height=120,
                                on_click=self._on_create_lesson_click,
                            ),
                        ],
                        spacing=20,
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
    
    def _build_students_section(self) -> ft.Container:
        """Построение секции учеников."""
        if not self.students:
            return ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "Ученики",
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color=Config.COLORS["dark"],
                        ),
                        ft.Container(
                            content=ft.Text(
                                "У вас пока нет прикрепленных учеников.\nНажмите 'Прикрепить ученика', чтобы добавить.",
                                size=16,
                                color=Config.COLORS["dark"],
                                text_align=ft.TextAlign.CENTER,
                            ),
                            padding=ft.padding.all(40),
                            alignment=ft.alignment.center,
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
        
        student_cards = []
        for student in self.students:
            # Получаем статистику ученика
            lessons = self.lesson_repo.get_user_lessons(student.id)
            completed_lessons = [l for l in lessons if l.status.value == "completed"]
            
            student_cards.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        student.full_name or student.username,
                                        size=18,
                                        weight=ft.FontWeight.BOLD,
                                        color=Config.COLORS["dark"],
                                    ),
                                    ft.Text(
                                        f"Уроков завершено: {len(completed_lessons)}",
                                        size=14,
                                        color=Config.COLORS["dark"],
                                    ),
                                    ft.Text(
                                        f"LessonCoin: {student.lesson_coins} | Рейтинг: {student.rating_points}",
                                        size=12,
                                        color=Config.COLORS["dark"],
                                    ),
                                ],
                                spacing=5,
                                expand=True,
                            ),
                            ft.IconButton(
                                icon=ft.icons.VISIBILITY,
                                tooltip="Просмотр прогресса",
                                on_click=lambda e, s=student: self._on_view_student_progress(s),
                            ),
                            ft.IconButton(
                                icon=ft.icons.DELETE,
                                tooltip="Открепить ученика",
                                icon_color=Config.COLORS["error"],
                                on_click=lambda e, s=student: self._on_detach_student(s),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=ft.padding.all(15),
                    border_radius=10,
                    bgcolor=Config.COLORS["light"],
                    border=ft.border.all(1, Config.COLORS["primary"]),
                )
            )
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Мои ученики",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
                    ),
                    ft.Column(
                        controls=student_cards,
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
        self.app.show_welcome_screen()
    
    def _on_attach_student_click(self, e: ft.ControlEvent) -> None:
        """Обработчик нажатия на кнопку 'Прикрепить ученика'."""
        self._show_attach_student_dialog()
    
    def _show_attach_student_dialog(self) -> None:
        """Показать диалог прикрепления ученика."""
        username_field = ft.TextField(
            label="Имя пользователя ученика",
            hint_text="Введите имя пользователя",
            expand=True,
            width=400,
        )
        
        def attach_student(e: ft.ControlEvent) -> None:
            username = username_field.value.strip()
            if not username:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Введите имя пользователя"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            # Находим ученика
            student = self.user_repo.get_user_by_username(username)
            if not student:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Ученик не найден"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            if student.role != UserRole.STUDENT:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Пользователь не является учеником"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            # Прикрепляем к учителю
            if self.app.current_user and self.app.current_user.id:
                student.teacher_id = self.app.current_user.id
                self.user_repo.update_user(student)
                
                dialog.open = False
                self.app.page.update()
                
                self._load_students()
                self.app.page.clean()
                self.app.page.add(self.build())
                self.app.page.update()
                
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Ученик {student.username} успешно прикреплен"),
                    bgcolor=Config.COLORS["success"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            dialog.open = False
            self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Прикрепить ученика"),
            content=ft.Container(
                content=username_field,
                padding=ft.padding.all(20),
            ),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Прикрепить", on_click=attach_student),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_create_lesson_click(self, e: ft.ControlEvent) -> None:
        """Обработчик нажатия на кнопку 'Создать урок'."""
        if not self.students:
            self.app.page.snack_bar = ft.SnackBar(
                content=ft.Text("Сначала прикрепите ученика"),
                bgcolor=Config.COLORS["error"],
            )
            self.app.page.snack_bar.open = True
            self.app.page.update()
            return
        
        # Показываем выбор ученика и эксперта
        self._show_create_lesson_dialog()
    
    def _show_create_lesson_dialog(self) -> None:
        """Показать диалог создания урока."""
        from experts.repository import ExpertRepository
        expert_repo = ExpertRepository()
        experts = expert_repo.get_all_experts()
        if not experts:
            from experts.models import DEFAULT_EXPERTS
            experts = DEFAULT_EXPERTS
        
        # Множественный выбор учеников
        student_checkboxes = []
        for student in self.students:
            checkbox = ft.Checkbox(
                label=student.full_name or student.username,
                value=False,
            )
            student_checkboxes.append((student.id, checkbox))
        
        expert_dropdown = ft.Dropdown(
            label="Выберите эксперта",
            options=[ft.dropdown.Option(e.id, e.name) for e in experts],
            expand=True,
            width=400,
        )
        
        lesson_text_field = ft.TextField(
            label="Текст урока",
            hint_text="Введите текст урока",
            multiline=True,
            min_lines=3,
            max_lines=5,
            expand=True,
            width=400,
        )
        
        def create_lesson(e: ft.ControlEvent) -> None:
            import threading
            import asyncio
            
            # Получаем выбранных учеников
            selected_students = [sid for sid, cb in student_checkboxes if cb.value]
            
            if not selected_students or not expert_dropdown.value or not lesson_text_field.value:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Заполните все поля и выберите хотя бы одного ученика"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            # Проверяем баланс учителя (15 LessonCoin за урок)
            from auth.repository import UserRepository
            from auth.service import AuthService
            user_repo = UserRepository()
            auth_service = AuthService()
            
            teacher = self.app.current_user
            if not teacher:
                return
            
            # Обновляем данные учителя из БД
            teacher = user_repo.get_user(teacher.id)
            if not teacher:
                return
            
            lesson_cost = 15
            if teacher.lesson_coins < lesson_cost:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Недостаточно LessonCoin. Требуется {lesson_cost}, у вас {teacher.lesson_coins}"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            dialog.open = False
            self.app.page.update()
            
            # Получаем данные эксперта
            expert = next((e for e in experts if e.id == expert_dropdown.value), None)
            if not expert:
                self.app.page.snack_bar = ft.SnackBar(
                    content=ft.Text("Эксперт не найден"),
                    bgcolor=Config.COLORS["error"],
                )
                self.app.page.snack_bar.open = True
                self.app.page.update()
                return
            
            teacher_id = self.app.current_user.id if self.app.current_user else None
            
            # Сохраняем lesson_cost для использования в потоке
            lesson_cost_value = lesson_cost
            
            def create_lessons_thread():
                async def create_lessons_async():
                    from lessons.service import LessonService
                    from auth.repository import UserRepository
                    lesson_service = LessonService()
                    user_repo = UserRepository()
                    auth_service = AuthService()
                    
                    # Обновляем данные учителя из БД перед проверкой
                    current_teacher = user_repo.get_user(teacher.id)
                    if not current_teacher:
                        return
                    
                    # Списываем LessonCoin за создание уроков (15 за каждый урок)
                    total_cost = lesson_cost_value * len(selected_students)
                    if current_teacher.lesson_coins < total_cost:
                        self.app.page.snack_bar = ft.SnackBar(
                            content=ft.Text(f"Недостаточно LessonCoin. Требуется {total_cost}, у вас {current_teacher.lesson_coins}"),
                            bgcolor=Config.COLORS["error"],
                        )
                        self.app.page.snack_bar.open = True
                        self.app.page.update()
                        return
                    
                    # Списываем монеты
                    auth_service.subtract_user_coins(current_teacher.id, total_cost)
                    
                    created_count = 0
                    for student_id in selected_students:
                        try:
                            # Создаем урок для ученика с teacher_id
                            lesson = await lesson_service.create_lesson(
                                user_id=student_id,
                                expert_id=expert.id,
                                expert_name=expert.name,
                                expert_specialty=expert.specialty,
                                input_text=lesson_text_field.value,
                                teacher_id=teacher_id
                            )
                            created_count += 1
                        except Exception as err:
                            print(f"Ошибка при создании урока для ученика {student_id}: {str(err)}")
                    
                    # Обновляем данные учителя в приложении
                    updated_teacher = user_repo.get_user(current_teacher.id)
                    if updated_teacher:
                        self.app.set_current_user(updated_teacher)
                    
                    # Обновляем UI
                    self.app.page.snack_bar = ft.SnackBar(
                        content=ft.Text(f"Создано уроков: {created_count} из {len(selected_students)}. Списано {total_cost} LessonCoin"),
                        bgcolor=Config.COLORS["success"] if created_count == len(selected_students) else Config.COLORS["error"],
                    )
                    self.app.page.snack_bar.open = True
                    self.app.page.update()
                
                asyncio.run(create_lessons_async())
            
            # Запускаем в отдельном потоке
            thread = threading.Thread(target=create_lessons_thread, daemon=True)
            thread.start()
            
            self.app.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"Создание уроков для {len(selected_students)} ученик(ов)..."),
                bgcolor=Config.COLORS["primary"],
            )
            self.app.page.snack_bar.open = True
            self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Создать урок для ученика"),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Выберите учеников:", size=14, weight=ft.FontWeight.BOLD),
                        ft.Container(
                            content=ft.Column(
                                controls=[cb for _, cb in student_checkboxes],
                                spacing=10,
                            ),
                            height=min(200, len(student_checkboxes) * 40),
                            width=400,
                        ),
                        ft.Divider(),
                        expert_dropdown,
                        lesson_text_field,
                    ],
                    spacing=15,
                    scroll=ft.ScrollMode.AUTO,
                ),
                padding=ft.padding.all(20),
                width=450,
            ),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Создать", on_click=create_lesson),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_view_student_progress(self, student) -> None:
        """Просмотр прогресса ученика."""
        # Показываем диалог с прогрессом
        lessons = self.lesson_repo.get_user_lessons(student.id)
        completed_lessons = [l for l in lessons if l.status.value == "completed"]
        
        progress_text = f"""
Имя: {student.full_name or student.username}
Уроков всего: {len(lessons)}
Уроков завершено: {len(completed_lessons)}
LessonCoin: {student.lesson_coins}
Рейтинг: {student.rating_points}
        """.strip()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Прогресс ученика"),
            content=ft.Container(
                content=ft.Text(progress_text, size=14),
                padding=ft.padding.all(20),
                width=400,
            ),
            actions=[
                ft.TextButton("Закрыть", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()
    
    def _on_detach_student(self, student) -> None:
        """Открепить ученика."""
        def confirm_detach(e: ft.ControlEvent) -> None:
            student.teacher_id = None
            self.user_repo.update_user(student)
            
            dialog.open = False
            self.app.page.update()
            
            self._load_students()
            self.app.page.clean()
            self.app.page.add(self.build())
            self.app.page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Открепить ученика"),
            content=ft.Text(f"Вы уверены, что хотите открепить {student.full_name or student.username}?"),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: setattr(dialog, "open", False) or self.app.page.update()),
                ft.TextButton("Открепить", on_click=confirm_detach, style=ft.ButtonStyle(color=Config.COLORS["error"])),
            ],
        )
        
        self.app.page.dialog = dialog
        dialog.open = True
        self.app.page.update()

