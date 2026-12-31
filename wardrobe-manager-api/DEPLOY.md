https://vercel.com/docs/frameworks/full-stack/django
****

## Vercel host configuration

Django adds Vercel's `VERCEL_URL`, `VERCEL_BRANCH_URL`, and
`VERCEL_PROJECT_PRODUCTION_URL` values to `ALLOWED_HOSTS`. In Vercel project
settings, enable access to system environment variables so those deployment
hostnames are available at runtime.

For additional custom domains, set `DJANGO_ALLOWED_HOSTS` to a comma-separated
list of hostnames, without `https://`. For example:

```text
wardrobe.example.com,api.wardrobe.example.com
```

## PostgreSQL database

Create a PostgreSQL database with a provider such as Vercel Marketplace, Neon,
or Supabase. Add the provider's connection URL as the `DATABASE_URL` environment
variable in Vercel for each environment you deploy (Production and Preview as
needed). Use the provider's pooled connection URL if one is offered, and keep
any required SSL options in the URL. Do not commit the connection URL.

When `DATABASE_URL` is set, Django uses it instead of the local PostgreSQL
settings. A Vercel deployment without `DATABASE_URL` fails with a clear
configuration error. Apply schema migrations from an environment that has
`DATABASE_URL` set:

```sh
python manage.py migrate
```