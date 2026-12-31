# Wardrobe Manager API
Stack: 
- python (using version 3.15.3)
- django-admin (version 6.1.4) 
- django REST API
- database: Postgresql 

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
python manage.py makemigrations app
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

```
python manage.py runserver
```

## Using Django Rest API 
reference, 
https://www.geeksforgeeks.org/python/how-to-create-a-basic-api-using-django-rest-framework/

## API authentication and owner access

The API uses HTTP Basic Authentication; API requests must include a Django user's
username and password. Use HTTPS outside local development because Basic
Authentication sends credentials with each request.

Non-staff users can view only wardrobe items and listings owned by their linked
`Owner` record. Item and listing creation assigns that owner automatically.
Staff users can access all items and listings and can choose an owner when
creating them. Link an account to an owner through the admin site or the
staff-only `/app/owners/` API using the `user_id` field. Unlinked accounts have
no owner-scoped records and cannot create items or listings.

Create a regular account and its linked owner profile with an unauthenticated
`POST /app/register/` request:

```json
{
  "username": "jane",
  "password": "a-strong-password",
  "email": "jane@example.com",
  "first_name": "Jane",
  "last_name": "Doe"
}
```

The password is stored as a Django password hash, not plaintext. Registration
creates a non-staff account. Only staff users can access all owners' data.
