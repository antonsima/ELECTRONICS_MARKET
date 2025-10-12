# DJANGO_COURSE_PROJ
## Описание
Данный проект - это реализация аттестационного проекта **онлайн платформы-торговой сети электроники** от *SkyPro*.
  
## Инструкция по установке  
Для того, чтобы проверить код из данного репозитория вам понадобятся **Python**, **Poetry** и **Pycharm**, так что перед началом убедитесь, что они установлены на ваш ПК (проект пишется на версии Python 3.12.7).
Если хотите использовать Python версии ниже, чем 3.12, необходимо отредактировать файл **pyproject.toml**.  
Найдите в нем строчки и вместо **3.12** впишите версию Python, которую хотите использовать:  
```
[tool.poetry.dependencies]  
python = "^3.12"  
```

После чего скачайте все файлы проекта одним архивом:  
```
<> Code -> Download ZIP  
```

Разархивируйте скачанный файл в любое удобное для Вас место.  
Откройте папку проекта **DRF_COURSE_PROJECT** с помощью **PyCharm**. 

Для работы приложения пропишите в терминале
~~~
poetry install
~~~
## Инструкция по использованию
Заполните .env файл вашими данными

~~~
SECRET_KEY=
DEBUG=

POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=
HOST=
PORT=
~~~

Запустите в терминале
~~~
python manage.py runserver
~~~

В **POSTMAN** можно проверить работу контроллеров. **URLS** можете найти в проекте, в папке **config, users и electronicsmarket**. Также управлять полноценно приложением можно через админку перейдя по адресу

~~~
http://127.0.0.1:8000/admin/
~~~

Тестового супер-пользователя можно создать с помощью команды

~~~
python manage.py csu
~~~

## Пример использования через API
Для работы зарегистрируйте пользователя
- **POST /users/register/ - Регистрация пользователя**
~~~
*JSON BODY*

{
    "password": "example",
    "email": "example@mail.ru"
}
~~~

Затем войдите под зарегистрированным пользователем
- **POST /users/login/ - Авторизация пользователя**
~~~
*JSON BODY*

{
    "password": "example",
    "email": "example@mail.ru"
}
~~~

Скопируйте **"access"** токен и вставьте его в поле во вкладке **Headers -> Authorization** после Bearer при всех последующих запросах
~~~
Key: Authorization;
Value: Bearer your_access_token_here
~~~

### 1. Работа с контактами
- **GET /api/contacts/ - Получить все контакты**
- **POST /api/contacts/ - Создать новый контакт**
~~~
*JSON Body*

{
    "email": "factory@example.com",
    "country": "Россия",
    "city": "Москва",
    "street": "Ленина",
    "house_number": "1"
}
~~~
- **GET /api/contacts/{id}/ - Получить конкретный контакт**
- **PUT /api/contacts/{id}/ - Полностью обновить контакт**
~~~
*JSON Body*

{
    "email": "new_factory@example.com",
    "country": "Россия", 
    "city": "Москва",
    "street": "Ленина",
    "house_number": "1А"
}
~~~
- **DELETE /api/contacts/{id}/ - Удалить контакт**

### 2. Работа с продуктами
- **GET /api/products/ - Все продукты**
- **POST /api/products/ - Создать продукт**
~~~
*JSON Body*

{
    "name": "Смартфон",
    "model": "X100",
    "release_date": "2023-01-15"
}
~~~

### 3. Работа с узлами сети (основная бизнес-логика)
- **Создание иерархии сети:**
~~~
*Создаем завод (уровень 0)*

POST localhost:8000/nodes/

*JSON Body*
{
    "name": "Электронный завод №1",
    "node_type": "factory",
    "contact": factory_contact_id,
    "products": [1, 2],  # ID продуктов
    "debt_to_supplier": 0.00
}

*Создаем розничную сеть (уровень 1), которая относится к заводу*

POST localhost:8000/nodes/

*JSON Body*
{
    "name": "Сеть магазинов 'Электроника'",
    "node_type": "retail", 
    "contact": retail_contact_id,
    "supplier": factory_id,  # Ссылка на завод
    "products": [1, 2, 3],
    "debt_to_supplier": 150000.50
}

*Создаем ИП (уровень 2), который относится к розничной сети*

POST localhost:8000/nodes/

*JSON Body*
{
    "name": "ИП Иванов А.С.",
    "node_type": "entrepreneur",
    "contact": entrepreneur_contact_id,
    "supplier": retail_id,  # Ссылка на розничную сеть
    "products": [2],
    "debt_to_supplier": 50000.00
}
~~~

- **GET /api/nodes/ - Все узлы сети**
- **GET /api/nodes/{id}/ - Конкретный узел**
- **GET /api/nodes/hierarchy/ - Полная иерархия сети**
~~~
*Результат покажет древовидную структуру:*

[
  {
    "id": 1,
    "name": "Электронный завод №1", 
    "node_type": "factory",
    "children": [
      {
        "id": 2,
        "name": "Сеть магазинов 'Электроника'",
        "node_type": "retail",
        "children": [
          {
            "id": 3, 
            "name": "ИП Иванов А.С.",
            "node_type": "entrepreneur",
            "children": []
          }
        ]
      }
    ]
  }
]
~~~

- **PATCH /api/nodes/{id}/ - Частичное обновление**
~~~
*JSON Body*

{
    "name": "Новое название сети",
    "contact": {
        "city": "Новый город"
    }
}

Попытка обновить задолженность будет проигнорирована

*JSON Body*
{
    "debt_to_supplier": "50"
}
~~~
### 4. Работа с сотрудниками и пользователями
- **GET /api/employees/ - Список активных сотрудников**
