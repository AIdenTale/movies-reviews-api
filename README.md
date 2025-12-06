# Movies Review API

API для системы отзывов на фильмы, построенное на FastAPI + SQLAlchemy + PostgreSQL + Redis.

## Особенности

- 🎬 Управление фильмами и их метаданными
- 📝 Система рецензий и комментариев
- ⭐ Рейтинги и оценки
- 👤 Аутентификация пользователей с JWT токенами
- 🔒 Авторизация с сохранением токенов в Redis
- 🏷️ Система тегов для рекомендаций
- 📋 Списки избранных и просмотренных фильмов

## Требования

- Python 3.8+
- PostgreSQL 16
- Redis

## Установка

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd movies-review-api
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Настройте базу данных PostgreSQL:
```bash
# Создайте базу данных
createdb movies_review

# Выполните миграции из init.sql
psql -d movies_review -f init.sql
```

5. Запустите Redis:
```bash
redis-server
```

6. Настройте конфигурацию в `config.yaml` (при необходимости)

7. Запустите приложение:
```bash
python run.py
```

API будет доступно по адресу: `http://localhost:8000`

Документация Swagger: `http://localhost:8000/docs`

## Docker (Рекомендуемый способ)

Самый простой способ запустить проект - использовать Docker:

### Быстрый запуск
```bash
# Клонируйте репозиторий
git clone <repository-url>
cd movies-review-api

# Запустите development окружение
make docker-dev
```

### Production окружение
```bash
# Запустите production окружение с nginx
make docker-prod
```

### Доступные сервисы при запуске через Docker

**Development (`make docker-dev`):**
- API: http://localhost:8000 (с hot reload)
- pgAdmin: http://localhost:5050 (admin@movies.com / admin123)
- Redis Commander: http://localhost:8081 (admin / admin123)
- Mailhog: http://localhost:8025 (для тестирования email)
- Jupyter Lab: http://localhost:8888 (token: movies-dev)

**Production (`make docker-prod`):**
- API: http://localhost:8000
- Nginx (с rate limiting): http://localhost:80
- pgAdmin: http://localhost:5050 (только в dev профиле)

### Управление Docker окружением
```bash
# Показать логи
make docker-dev-logs

# Остановить окружение
make docker-dev-stop

# Полная очистка
make docker-clean
```

## Конфигурация

Все настройки хранятся в файле `config.yaml`:

- **database**: настройки подключения к PostgreSQL
- **redis**: настройки подключения к Redis
- **jwt**: настройки JWT токенов
- **app**: настройки приложения
- **rating**: настройки валидации рейтингов (min/max значения)
- **pagination**: настройки пагинации
- **recommendations**: настройки системы рекомендаций
- **security**: настройки безопасности (длина пароля, rounds bcrypt)
- **cors**: настройки CORS

### Основные параметры конфигурации:
```yaml
rating:
  min_rating: 1.0
  max_rating: 10.0

pagination:
  default_page_size: 10
  max_page_size: 100

recommendations:
  max_recommendations: 10
  fallback_to_random: true

security:
  password_min_length: 8
  bcrypt_rounds: 12
```

## API Эндпоинты

### Аутентификация (без авторизации)
- `POST /api/v1/user/register` - Регистрация пользователя
- `POST /api/v1/user/auth` - Аутентификация (получение JWT токена)

### Фильмы (частично без авторизации)
- `GET /api/v1/movie/{id}` - Получение фильма (без авторизации)
- `POST /api/v1/movie/{id}?actions=[]` - Добавить в избранное/просмотренные (требует авторизации)
- `GET /api/v1/movie/select/?ids=[]` - Рекомендации по списку фильмов (без авторизации)  
- `GET /api/v1/movie/select?id={id}` - Похожие фильмы (без авторизации)
- `GET /api/v1/movie/favorite` - Избранные фильмы (требует авторизации)
- `GET /api/v1/movie/watched` - Просмотренные фильмы (требует авторизации)

### Рецензии (требуют авторизации, кроме получения)
- `GET /api/v1/review/{id}` - Получение рецензии (без авторизации)
- `POST /api/v1/review/{movie_id}` - Создание рецензии (требует авторизации)
- `GET /api/v1/review/rate/{id}?rate={rating}` - Оценка рецензии (требует авторизации)

### Комментарии (требуют авторизации, кроме получения)
- `GET /api/v1/comment/{id}` - Получение комментария (без авторизации)
- `POST /api/v1/comment/{movie_id}` - Создание комментария (требует авторизации)
- `GET /api/v1/comment/rate/{id}?rate={rating}` - Оценка комментария (требует авторизации)

## Авторизация

Для защищенных эндпоинтов используйте JWT токен в заголовке:

```
Authorization: Bearer <your-jwt-token>
```

## Примеры использования

### Регистрация пользователя
```bash
curl -X POST "http://localhost:8000/api/v1/user/register" \
     -H "Content-Type: application/json" \
     -d '{
       "username": "john_doe",
       "email": "john@example.com",
       "password": "securepassword",
       "age": 25,
       "city": "Moscow"
     }'
```

### Аутентификация
```bash
curl -X POST "http://localhost:8000/api/v1/user/auth" \
     -H "Content-Type: application/json" \
     -d '{
       "username": "john_doe",
       "password": "securepassword"
     }'
```

### Добавление фильма в избранное
```bash
curl -X POST "http://localhost:8000/api/v1/movie/1?actions=make_favorite&actions=make_watched" \
     -H "Authorization: Bearer <your-token>"
```

### Создание рецензии
```bash
curl -X POST "http://localhost:8000/api/v1/review/1" \
     -H "Authorization: Bearer <your-token>" \
     -H "Content-Type: application/json" \
     -d '{
       "review_text": "Отличный фильм! Рекомендую всем."
     }'
```

## Тестирование API

В проекте есть файл `api_tests.http` с готовыми HTTP-запросами для тестирования всех эндпоинтов. Используйте:
- VS Code с расширением REST Client
- IntelliJ IDEA / WebStorm с встроенной поддержкой .http файлов
- Или любой другой HTTP-клиент

### Makefile команды

Проект включает Makefile с полезными командами:

```bash
make help              # Показать все доступные команды
make docker-dev        # Запустить development окружение
make docker-prod       # Запустить production окружение
make test              # Запустить тесты
make lint              # Проверить код линтером
make format            # Отформатировать код
make db-reset          # Сбросить базу данных
make backup            # Создать резервную копию БД
```

## Структура проекта

```
movies-review-api/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py          # Эндпоинты аутентификации
│   │       ├── movie.py         # Эндпоинты фильмов
│   │       ├── review.py        # Эндпоинты рецензий
│   │       └── comment.py       # Эндпоинты комментариев
│   ├── core/
│   │   ├── dependencies.py     # Зависимости авторизации
│   │   └── security.py         # JWT и безопасность
│   ├── models/
│   │   ├── database.py         # Настройки БД
│   │   ├── user.py             # Модель пользователя
│   │   ├── movie.py            # Модели фильмов
│   │   ├── review.py           # Модели рецензий
│   │   └── comment.py          # Модели комментариев
│   ├── schemas/
│   │   ├── user.py             # Pydantic схемы пользователей
│   │   ├── movie.py            # Pydantic схемы фильмов
│   │   ├── review.py           # Pydantic схемы рецензий
│   │   └── comment.py          # Pydantic схемы комментариев
│   ├── config.py               # Конфигурация приложения
│   └── main.py                 # Основное приложение FastAPI
├── config.yaml                 # Файл конфигурации
├── init.sql                    # SQL схема базы данных
├── requirements.txt            # Зависимости Python
└── run.py                      # Скрипт запуска
```

## Особенности реализации

### Модификаторы фильмов
При `POST /api/v1/movie/{id}` можно передать параметры:
- `make_favorite` - добавить в избранное
- `make_watched` - отметить как просмотренный

### Система рейтингов
- В рецензиях и комментариях `rating` - сумма всех оценок
- `rating_counter`/`rating_count` - количество оценок
- Средний рейтинг = `rating / rating_counter`

### Рекомендации
Система рекомендаций основана на тегах фильмов:
- Анализирует теги выбранных фильмов
- Находит фильмы с похожими тегами
- Сортирует по количеству совпадений

### Валидация просмотра
Пользователь может создавать рецензии и комментарии, а также ставить оценки, только если отметил фильм как просмотренный.

## Разработка

### Docker (рекомендуется)
```bash
# Запустить все сервисы для разработки
make docker-dev

# Подключиться к контейнеру приложения
make shell

# Посмотреть логи приложения
make docker-dev-logs
```

### Локальная разработка
```bash
# Установить зависимости
make install

# Запустить сервер разработки
make dev
```

**Настройки для разработки:**
- Автоперезагрузка: установите `debug: true` в `config.yaml`
- Логирование: установите `echo: true` для базы данных в конфиге
- Тестирование: используйте интерактивную документацию по адресу `/docs`

### Анализ данных
Используйте Jupyter Lab для анализа данных:
- Доступ: http://localhost:8888 (token: movies-dev)
- Примеры notebooks в папке `notebooks/`
- Подключение к PostgreSQL и Redis из notebooks

## База данных

Схема базы данных включает:
- `users` - пользователи
- `movies` - фильмы
- `tags` - теги/жанры
- `movie_tags` - связь фильмов и тегов
- `reviews` - рецензии
- `comments` - комментарии
- `user_movie` - отношения пользователя к фильмам
- `user_review` - связь пользователей и рецензий

## Безопасность

- Пароли хешируются с использованием bcrypt
- JWT токены сохраняются в Redis для быстрой валидации
- Защищенные эндпоинты требуют валидного токена в Redis
- Автоматическое истечение токенов

## Архитектура и Производительность

### Docker Compose сервисы
- **postgres**: PostgreSQL 16 с автоматической инициализацией БД
- **redis**: Redis 7 для кэширования и сессий
- **api**: FastAPI приложение (с hot reload в dev режиме)
- **nginx**: Reverse proxy с rate limiting (только в production)
- **pgadmin**: Веб-интерфейс для управления БД (dev)
- **redis-commander**: Веб-интерфейс для Redis (dev)
- **jupyter**: Jupyter Lab для анализа данных (dev)

### Производительность
- **Rate Limiting**: настроено в nginx (10 req/s для API, 5 req/s для auth)
- **Connection Pooling**: SQLAlchemy с асинхронным движком
- **Кэширование**: Redis для JWT токенов
- **Gzip сжатие**: настроено в nginx для JSON ответов

### Мониторинг
- Health checks для всех сервисов
- Structured logging
- Metrics endpoints (health, docs)

## TODO

- [ ] Добавить пагинацию для списков
- [ ] Реализовать анализ тональности для рецензий  
- [ ] Добавить загрузку изображений для постеров
- [ ] Расширить систему рекомендаций
- [ ] Добавить админ-панель
- [ ] Реализовать поиск по фильмам
- [ ] Добавить уведомления
- [ ] Интеграция с Prometheus для метрик
- [ ] CI/CD pipeline
- [ ] Automated testing в Docker