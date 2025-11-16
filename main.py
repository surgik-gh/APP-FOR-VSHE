"""
Главный файл приложения VSHE.
Образовательное приложение с виртуальными экспертами и геймификацией.
"""
import flet as ft
from ui.app import VSHEApp


def main(page: ft.Page):
    """Точка входа в приложение."""
    app = VSHEApp(page)
    app.run()


if __name__ == "__main__":
    ft.app(target=main)

