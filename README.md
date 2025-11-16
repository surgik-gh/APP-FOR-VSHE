# VSHE - Виртуальные Эксперты

Образовательное приложение с виртуальными экспертами и геймификацией для детей от 6 лет.

## Установка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Создайте файл `.env` в корне проекта:
```
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_API_URL=https://api.deepseek.com/v1/chat/completions
DATABASE_PATH=vshe.db
```

3. Запустите приложение:
```bash
python main.py
```

## Структура проекта

```
ailesson/
├── core/           # Ядро приложения
├── auth/           # Аутентификация
├── lessons/        # Уроки и квизы
├── experts/        # Виртуальные эксперты
├── gamification/   # Игровые механики
├── ui/             # Flet компоненты
└── api/            # Работа с DeepSeek
```

## Этапы разработки

См. `.cursor/rules/roadmap.mdc` для подробного плана разработки.

