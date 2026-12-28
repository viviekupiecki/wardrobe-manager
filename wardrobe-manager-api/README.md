
## Installing Postgresql
export psql to your PATH
```
export PATH="/Library/PostgreSQL/19/bin:$PATH"
```

then run `source ~/.zshrc`

```
psql -h localhost -p 5432 -U postgres -d wardrobe_manager
```
```
createdb -U postgres wardrobe_manager
```

```
brew install --cask tablepro
```

## Django Migrations

*Source: https://docs.djangoproject.com/en/6.1/intro/tutorial02/*

Create migrations for model changes,
```
python manage.py makemigrations wardrobe
```

Apply changes to the database

```
python manage.py migrate
```
The reason that there are separate commands to make and apply migrations is because you’ll commit migrations to your version control system and ship them with your app; they not only make your development easier, they’re also usable by other developers and in production.

inteact with the API,

```
python manage.py shell
```

## Managing the Django Admin 
- Username: vkupiec
- Email: vkupiecki@gmail.com
- Password: password

```
python manage.py runserver
```

## Using Django Rest API 
reference, 
https://www.geeksforgeeks.org/python/how-to-create-a-basic-api-using-django-rest-framework/
