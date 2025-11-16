"""
Экран результатов викторины.
"""
import flet as ft
from typing import TYPE_CHECKING
from core.config import Config
from lessons.service import LessonService
from auth.service import AuthService
from gamification.service import GamificationService
from core.exceptions import ValidationError

if TYPE_CHECKING:
    from ui.app import VSHEApp


class QuizResultsScreen:
    """Экран результатов викторины."""
    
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
        self.auth_service = AuthService()
        self.gamification_service = GamificationService()
        self.lesson = self.service.get_lesson(lesson_id)
        self.quiz = self.lesson.quiz if self.lesson else None
        self.coins_earned = 0  # Количество заработанных монет
        self.rating_earned = 0  # Количество заработанных очков рейтинга
        self.unlocked_achievements = []  # Разблокированные достижения
        self._calculate_and_award_rewards()
    
    def _calculate_and_award_rewards(self) -> None:
        """
        Подсчет правильных ответов и начисление наград.
        - Начисляется 2 монеты за каждый правильный ответ
        - Начисляется 15 очков рейтинга за правильный ответ
        - Начисляется 2 очка рейтинга за неправильный ответ
        - Проверяются и разблокируются достижения
        Награды начисляются только один раз.
        """
        if not self.quiz or not self.app.current_user:
            return
        
        correct, total = self.quiz.get_score()
        wrong = total - correct
        
        # Подсчитываем награды
        coins_per_correct = 2
        rating_per_correct = 15
        rating_per_wrong = 2
        
        self.coins_earned = correct * coins_per_correct
        self.rating_earned = (correct * rating_per_correct) + (wrong * rating_per_wrong)
        
        # Проверяем, были ли уже начислены награды
        if self.quiz.coins_awarded:
            # Если награды уже начислены, просто подсчитываем их для отображения
            return
        
        # Начисляем монеты
        if self.coins_earned > 0:
            try:
                updated_user = self.auth_service.add_user_coins(
                    self.app.current_user.id,
                    self.coins_earned
                )
                self.app.set_current_user(updated_user)
            except ValidationError:
                self.coins_earned = 0
        
        # Начисляем очки рейтинга
        if self.rating_earned > 0:
            try:
                updated_user = self.auth_service.add_user_rating(
                    self.app.current_user.id,
                    self.rating_earned
                )
                self.app.set_current_user(updated_user)
            except ValidationError:
                self.rating_earned = 0
        
        # Проверяем достижения
        try:
            # Проверяем идеальную викторину
            perfect_achievement = self.gamification_service.check_perfect_quiz_achievement(
                self.app.current_user.id,
                correct,
                total
            )
            if perfect_achievement:
                self.unlocked_achievements.append(perfect_achievement)
            
            # Проверяем серию правильных ответов
            # Подсчитываем максимальную серию правильных ответов
            max_streak = 0
            current_streak = 0
            for question in self.quiz.questions:
                if question.is_correct():
                    current_streak += 1
                    max_streak = max(max_streak, current_streak)
                else:
                    current_streak = 0
            
            if max_streak >= 5:
                streak_achievement = self.gamification_service.check_quiz_streak_achievement(
                    self.app.current_user.id,
                    max_streak
                )
                if streak_achievement:
                    self.unlocked_achievements.append(streak_achievement)
            
            # Проверяем достижения по рейтингу
            rating_achievements = self.gamification_service.check_rating_milestone_achievement(
                self.app.current_user.id
            )
            self.unlocked_achievements.extend(rating_achievements)
            
            # Проверяем достижения по монетам
            coins_achievements = self.gamification_service.check_coins_earned_achievement(
                self.app.current_user.id
            )
            self.unlocked_achievements.extend(coins_achievements)
            
            # Завершаем урок и проверяем достижения по завершенным урокам
            if self.lesson and self.lesson.status.value != "completed":
                self.service.complete_lesson(self.lesson)
                # Проверяем достижение "Первый урок"
                first_achievement = self.gamification_service.check_first_lesson_achievement(
                    self.app.current_user.id
                )
                if first_achievement:
                    self.unlocked_achievements.append(first_achievement)
                
                # Проверяем достижения по количеству завершенных уроков
                lessons_achievements = self.gamification_service.check_lessons_completed_achievement(
                    self.app.current_user.id
                )
                self.unlocked_achievements.extend(lessons_achievements)
        except Exception:
            # Игнорируем ошибки при проверке достижений
            pass
        
        # Отмечаем, что награды были начислены
        self.quiz.coins_awarded = True
        # Сохраняем изменения в БД
        self.service.repository.update_quiz_answers(self.quiz)
        
    def build(self) -> ft.Container:
        """
        Построение UI экрана.
        
        Returns:
            Контейнер с содержимым экрана
        """
        if not self.quiz:
            return self._build_error_screen()
        
        correct, total = self.quiz.get_score()
        percentage = (correct / total * 100) if total > 0 else 0
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    self._build_header(),
                    self._build_content(correct, total, percentage),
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
                        "Результаты не найдены",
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
                    ft.Text(
                        "Результаты викторины",
                        size=24,
                        weight=ft.FontWeight.BOLD,
                        color=Config.COLORS["dark"],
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
    
    def _build_content(self, correct: int, total: int, percentage: float) -> ft.Container:
        """
        Построение основного содержимого.
        
        Args:
            correct: Количество правильных ответов
            total: Всего вопросов
            percentage: Процент правильных ответов
        """
        # Определяем цвет и сообщение в зависимости от результата
        if percentage >= 80:
            result_color = Config.COLORS["success"]
            result_emoji = "🎉"
            result_text = "Отлично!"
        elif percentage >= 60:
            result_color = Config.COLORS["accent"]
            result_emoji = "👍"
            result_text = "Хорошо!"
        else:
            result_color = Config.COLORS["error"]
            result_emoji = "💪"
            result_text = "Попробуй еще раз!"
        
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(
                                    result_emoji,
                                    size=64,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                                ft.Text(
                                    result_text,
                                    size=32,
                                    weight=ft.FontWeight.BOLD,
                                    color=result_color,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                                ft.Text(
                                    f"Правильных ответов: {correct} из {total}",
                                    size=20,
                                    color=Config.COLORS["dark"],
                                    text_align=ft.TextAlign.CENTER,
                                ),
                                ft.Text(
                                    f"{percentage:.0f}%",
                                    size=48,
                                    weight=ft.FontWeight.BOLD,
                                    color=result_color,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                                ft.Container(
                                    content=ft.Column(
                                        controls=[
                                            ft.Row(
                                                controls=[
                                                    ft.Icon(
                                                        ft.icons.MONETIZATION_ON,
                                                        color="#FFD700",
                                                        size=32,
                                                    ),
                                                    ft.Text(
                                                        f"+{self.coins_earned} LessonCoin",
                                                        size=24,
                                                        weight=ft.FontWeight.BOLD,
                                                        color="#FFD700",
                                                    ),
                                                ],
                                                alignment=ft.MainAxisAlignment.CENTER,
                                                spacing=10,
                                            ),
                                            ft.Row(
                                                controls=[
                                                    ft.Icon(
                                                        ft.icons.STAR,
                                                        color=Config.COLORS["primary"],
                                                        size=32,
                                                    ),
                                                    ft.Text(
                                                        f"+{self.rating_earned} очков рейтинга",
                                                        size=20,
                                                        weight=ft.FontWeight.BOLD,
                                                        color=Config.COLORS["primary"],
                                                    ),
                                                ],
                                                alignment=ft.MainAxisAlignment.CENTER,
                                                spacing=10,
                                            ),
                                        ],
                                        spacing=10,
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    visible=self.coins_earned > 0 or self.rating_earned > 0,
                                    padding=ft.padding.symmetric(vertical=10),
                                ),
                                # Отображение разблокированных достижений
                                ft.Container(
                                    content=ft.Column(
                                        controls=[
                                            ft.Text(
                                                "🎉 Новые достижения!",
                                                size=20,
                                                weight=ft.FontWeight.BOLD,
                                                color=Config.COLORS["success"],
                                                text_align=ft.TextAlign.CENTER,
                                            ),
                                            *[
                                                ft.Container(
                                                    content=ft.Row(
                                                        controls=[
                                                            ft.Text(
                                                                achievement.icon,
                                                                size=32,
                                                            ),
                                                            ft.Column(
                                                                controls=[
                                                                    ft.Text(
                                                                        achievement.name,
                                                                        size=16,
                                                                        weight=ft.FontWeight.BOLD,
                                                                        color=Config.COLORS["dark"],
                                                                    ),
                                                                    ft.Text(
                                                                        achievement.description,
                                                                        size=14,
                                                                        color=Config.COLORS["dark"],
                                                                    ),
                                                                ],
                                                                spacing=5,
                                                                expand=True,
                                                            ),
                                                        ],
                                                        spacing=15,
                                                    ),
                                                    padding=ft.padding.all(15),
                                                    border_radius=10,
                                                    bgcolor=Config.COLORS["light"],
                                                )
                                                for achievement in self.unlocked_achievements
                                            ],
                                        ],
                                        spacing=10,
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                    ),
                                    visible=len(self.unlocked_achievements) > 0,
                                    padding=ft.padding.symmetric(vertical=10),
                                ),
                                ft.Container(
                                    content=ft.ProgressBar(
                                        value=percentage / 100,
                                        color=result_color,
                                        bgcolor=Config.COLORS["light"],
                                    ),
                                    height=20,
                                    border_radius=10,
                                    width=400,
                                ),
                                ft.ElevatedButton(
                                    "Вернуться к уроку",
                                    icon=ft.icons.BOOK,
                                    on_click=lambda _: self.app.show_lesson_screen(self.lesson_id),
                                    style=ft.ButtonStyle(
                                        color=ft.colors.WHITE,
                                        bgcolor=Config.COLORS["primary"],
                                        padding=ft.padding.symmetric(horizontal=30, vertical=15),
                                    ),
                                ),
                                ft.ElevatedButton(
                                    "На главную",
                                    icon=ft.icons.HOME,
                                    on_click=lambda _: self.app.show_main_screen(self.app.current_expert),
                                    style=ft.ButtonStyle(
                                        color=Config.COLORS["dark"],
                                        bgcolor=Config.COLORS["light"],
                                        padding=ft.padding.symmetric(horizontal=30, vertical=15),
                                    ),
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=20,
                        ),
                        padding=ft.padding.all(40),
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
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            padding=ft.padding.all(30),
            expand=True,
        )

