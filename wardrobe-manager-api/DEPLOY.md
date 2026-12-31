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