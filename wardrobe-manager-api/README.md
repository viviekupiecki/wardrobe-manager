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

Install the application dependencies from the API project directory:

```sh
python3 -m pip install -r requirements.txt
```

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
Now, start the server: 

```
python manage.py runserver
```
Open `127.0.0.1:8000/` in your browser; you get the home page of the project

## Seeding Data
*Source: https://medium.com/@anindya.lokeswara/django-data-seeding-a-quick-guide-b8cfd72be4cc*

For Unix-based systems, the script will be saved as a .sh (shell) file. The script might look like this:
```
python manage.py loaddata fixtures/data.json
```


## Using Django Rest API 
Sources 
- https://www.geeksforgeeks.org/python/how-to-create-a-basic-api-using-django-rest-framework/
- https://github.com/Brobin/django-seed

## API authentication and owner access
The API uses HTTP Basic Authentication; API requests must include a Django user's
username and password. Use HTTPS outside local development because Basic
Authentication sends credentials with each request.

- Non-admin users can view only wardrobe items and listings owned by their linked
`Owner` record. 
- Item creation assigns that owner automatically. Listing
creation derives the listing owner from the selected wardrobe item. 
- Users with the `app.is_admin` permission can access all items and listings and create a
listing for any owner's item; the item still determines the listing owner.
- Superusers also have this permission through Django's standard permission
checks. Link an account to an owner through the staff-only Django admin site or
the admin-only `/app/owners/` API using the `user_id` field. 
- Unlinked accounts have no owner-scoped records and cannot create items or listings.

Grant API administration to a user with the `app.is_admin` permission:

```python
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from app.models import Owner

content_type = ContentType.objects.get_for_model(Owner)
permission = Permission.objects.get(
    content_type=content_type,
    codename="is_admin",
)
user.user_permissions.add(permission)
```

This permission controls API access; Django's built-in admin site separately
requires `is_staff`.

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
creates a non-staff account. API access to all owners' data requires
`app.is_admin` or a superuser account.

## Apparel listing rules
Create listings at `POST /app/wardrobe-apparel-listings/` with a
`wardrobe_item_id` and `platform_id`. Only items whose lifecycle is `OWN` can
be listed. Regular users can list only their own items; users with
`app.is_admin` (including superusers) can list any owner's item. The listing's
owner is always derived from the item's owner, never supplied by the request.

New listings start as `DRAFT` or `LISTED`. A `LISTED` listing requires a
`listing_url` and `listed_at`, and an item can have at most one `LISTED`
listing per platform. Mark a listing `SOLD` by updating it with `sold_at` and
`selling_price`. This atomically changes the wardrobe item's lifecycle to
`SOLD` and changes any other `LISTED` listings for that item to `WITHDRAWN`.
An item with an active listing cannot be moved out of `OWN` until those
listings are withdrawn or sold. Sold and withdrawn listings cannot be reopened;
sold listings and wardrobe items with listing history cannot be deleted,
preserving the sale record.

Example sale update:

```json
{
  "status": "SOLD",
  "sold_at": "2025-01-02T12:00:00Z",
  "selling_price": "22.00"
}
```
