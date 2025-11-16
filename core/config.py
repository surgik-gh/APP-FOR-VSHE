"""
Конфигурация приложения.
"""
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Класс для хранения конфигурации приложения."""
    
    # API настройки
    DEEPSEEK_API_KEY: Optional[str] = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_API_URL: str = os.getenv("DEEPSEEK_API_URL", "https://openrouter.ai/api/v1/chat/completions")
    
    # База данных
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "vshe.db")
    
    # Настройки приложения
    APP_TITLE: str = "VSHE - Виртуальные Эксперты"
    APP_WIDTH: int = 1200
    APP_HEIGHT: int = 800
    
    # Цветовая палитра
    COLORS = {
        "primary": "#4361EE",
        "secondary": "#3A0CA3",
        "accent": "#4CC9F0",
        "pink": "#F72585",
        "purple": "#7209B7",
        "success": "#38B000",
        "error": "#EF476F",
        "light": "#F8F9FA",
        "dark": "#212529",
    }

