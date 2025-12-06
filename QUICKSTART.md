# Quick Start Guide - Movies Review API

Быстрое руководство по запуску Movies Review API за 5 минут.

## 🚀 Самый быстрый способ (Docker)

### Предварительные требования
- Docker и Docker Compose установлены
- Порты 8000, 5432, 6379 свободны

### 1. Клонируйте репозиторий
```bash
git clone <your-repository-url>
cd movies-review-api
```

### 2. Запустите все сервисы одной командой
```bash
make docker-dev
```

**Готово!** 🎉

Сервисы будут доступны по адресам:
- **API**: http://localhost:8000 (документация: http://localhost:8000/docs)
- **pgAdmin**: http://localhost:5050 (admin@movies.com / admin123)
- **Redis Commander**: http://localhost:8081 (admin / admin123)
- **Jupyter Lab**: http://localhost:8888 (token: movies-dev)

## 📝 Первые шаги с API

### 1. Создайте пользователя
```bash
curl -X POST "http://localhost:8000/api/v1/user/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123",
    "age": 25,
    "city": "Moscow"
  }'
```

### 2. Войдите в систему
```bash
curl -X POST "http://localhost:8000/api/v1/user/auth" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "password123"
  }'
```

Сохраните полученный `access_token` для дальнейших запросов.

### 3. Добавьте фильм в просмотренные
```bash
curl -X POST "http://localhost:8000/api/v1/movie/1?actions=make_watched" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 4. Создайте рецензию
```bash
curl -X POST "http://localhost:8000/api/v1/review/1" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "review_text": "Отличный фильм!"
  }'
```

## 🛠️ Полезные команды

```bash
# Посмотреть логи приложения
make docker-dev-logs

# Остановить все сервисы
make docker-dev-stop

# Перезапустить сервисы
make docker-dev-stop && make docker-dev

# Подключиться к контейнеру приложения
make shell

# Подключиться к базе данных
make db-shell

# Создать бэкап БД
make backup
```

## 🔧 Настройка данных

### Добавление тестовых данных через pgAdmin:
1. Откройте http://localhost:5050
2. Войдите: admin@movies.com / admin123  
3. Подключение к БД уже настроено автоматически
4. Добавьте тестовые фильмы и теги:

```sql
-- Добавить тестовые теги
INSERT INTO tags (name, type) VALUES 
  ('Action', 'genre'),
  ('Drama', 'genre'),
  ('Comedy', 'genre');

-- Добавить тестовый фильм  
INSERT INTO movies (title, description, release_year) VALUES 
  ('Test Movie', 'A great test movie', 2023);

-- Связать фильм с тегами
INSERT INTO movie_tags (movie_id, tag_id) VALUES 
  (1, 1), (1, 2);
```

## 📊 Тестирование API

### Используйте готовые HTTP-запросы:
- Откройте файл `api_tests.http` в VS Code с расширением REST Client
- Или используйте любой HTTP-клиент (Postman, Insomnia)

### Основные эндпоинты для тестирования:
- `GET /api/v1/movie/1` - получить фильм
- `GET /api/v1/movie/select?id=1` - похожие фильмы  
- `GET /api/v1/movie/favorite` - избранные (требует авторизации)
- `POST /api/v1/review/1` - создать рецензию (требует авторизации)

## 🐛 Решение проблем

### Порты заняты
```bash
# Проверить занятые порты
lsof -i :8000
lsof -i :5432
lsof -i :6379

# Остановить все Docker контейнеры
docker stop $(docker ps -aq)
```

### Проблемы с правами доступа
```bash
# Сбросить права на файлы
sudo chown -R $USER:$USER .
```

### Очистка Docker (если что-то пошло не так)
```bash
make docker-clean
```

### Полная переустановка
```bash
make docker-clean
make docker-dev
```

## 📚 Что дальше?

1. **Изучите документацию**: http://localhost:8000/docs
2. **Анализируйте данные**: http://localhost:8888 (Jupyter Lab)
3. **Управляйте БД**: http://localhost:5050 (pgAdmin)
4. **Читайте полный README.md** для продвинутых настроек

## 🎯 Production запуск

Для production используйте:
```bash
make docker-prod
```

Это запустит:
- API с Gunicorn
- Nginx с rate limiting
- PostgreSQL и Redis в production режиме

---

**Нужна помощь?** Проверьте `README.md` или создайте issue в репозитории.