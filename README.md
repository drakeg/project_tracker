# project_tracker

[![License](https://img.shields.io/github/license/drakeg/project_tracker)](https://github.com/drakeg/project_tracker/blob/master/LICENSE)


A Django and Django REST Framework project tracker.

## Docker Compose

The recommended local setup uses Docker Compose.

1. Create your local environment file:

   ```bash
   cp .env.example .env
   ```

2. Adjust values in `.env` if needed. The application port is controlled by
   `APP_PORT`, so no Compose file edits are required:

   ```dotenv
   APP_PORT=8000
   DJANGO_SECRET_KEY=change-me-for-local-development
   DJANGO_DEBUG=true
   DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
   API_ALLOW_ANONYMOUS=false
   ```

3. Build and start the application:

   ```bash
   docker compose up --build
   ```

4. Open the application at `http://localhost:8000/projects/`, replacing
   `8000` with your configured `APP_PORT`.

The container applies the checked-in Django migrations before starting the
development server. Compose probes the database-backed health endpoint on the
configured internal port, with a 60-second migration startup grace period.
Use `docker compose up -d --build --wait` to wait for health and
`docker compose ps` to inspect status. The local probe requires HTTP access
on loopback; retain `127.0.0.1` in allowed hosts. For HTTPS production, use
a deployment-specific health probe rather than this development Compose check.
Stop it with `Ctrl-C`, or run `docker compose down` from
another terminal.

## Local Python setup

1. Create and activate a Python virtual environment.
2. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Set local configuration as needed:

   ```bash
   export DJANGO_SECRET_KEY="local-development-secret"
   export DJANGO_DEBUG=true
   export DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1"
   ```

4. Run Django checks and tests:

   ```bash
   python manage.py check
   python manage.py makemigrations --check --dry-run
   python manage.py test
   ```

5. Start the development server:

   ```bash
   python manage.py runserver
   ```

## API

The REST API is available under `/api/projects/`.

Current resources include:

- `/api/projects/trackers/`
- `/api/projects/contacts/`
- `/api/projects/dtcontacts/`
- `/api/projects/tasks/`
- `/api/projects/alignments/`
- `/api/projects/maturity-models/`
- `/api/projects/comments/`
- `/api/projects/updates/`
- `/api/projects/keywords/`
- `/api/projects/status/`

Lookup-value endpoints for status, keyword, task, alignment, and maturity model
reject case-insensitive duplicates on both create and update.

Tracker list queries support:

- `status=<id>`
- `task=<id>`
- `contact=<id>`
- `dtcontact=<id>`
- `alignment=<id>`
- `maturitymodel=<id>`
- `keyword=<id>`
- `start_date_gte=YYYY-MM-DD`
- `end_date_lte=YYYY-MM-DD`
- `search=<title text>`
- `ordering=title|start_date|end_date|create_date` (prefix with `-` for descending)

Example:

```text
/api/projects/trackers/?status=2&keyword=4&search=migration&ordering=-start_date
```

Relationship filter values must be integers, and date filters must use
`YYYY-MM-DD`. Malformed values return HTTP `400` with the offending query
parameter as the error key instead of reaching the database layer.

Comment and update list queries support:

- `tracker=<id>`
- `user=<contact id>`
- `date_gte=YYYY-MM-DD`
- `date_lte=YYYY-MM-DD`
- `search=<text>`
- `ordering=comment_date` for comments
- `ordering=update_date` for updates

Tracker writes accept relationship IDs while responses keep nested relationship
details. Supported write fields include:

- `task_id`
- `dtcontact_id`
- `status_id`
- `alignment_id`
- `maturitymodel_id`
- `keyword_ids` (array of keyword IDs)

Example:

```json
{
  "title": "Modernize API",
  "task_id": 3,
  "status_id": 2,
  "keyword_ids": [1, 4]
}
```

List endpoints use page-number pagination. The default page size is controlled by
`API_PAGE_SIZE` (default `50`), clients can request a smaller page with
`page_size=<n>`, and `API_MAX_PAGE_SIZE` caps client-requested page sizes
(default `200`).

Paginated responses use DRF's standard envelope:

```json
{
  "count": 125,
  "next": "http://example/api/projects/trackers/?page=2",
  "previous": null,
  "results": []
}
```

Tracker list queries eagerly load their single-value relationships and prefetch
keywords so nested tracker responses do not introduce per-row relationship
queries as page sizes grow.

API data endpoints require authentication by default. Django REST Framework
Basic Authentication and Session Authentication are enabled. The browsable API
login/logout routes are available under `/api-auth/`.

For trusted local development only, anonymous access can be enabled with:

```dotenv
API_ALLOW_ANONYMOUS=true
```

Do not enable anonymous API access on an exposed deployment unless that is an
intentional product requirement.

Third-party integrations can use hashed developer API keys via the
`X-API-Key` header. Keys are tied to Django users and carry a `free`,
`developer`, or `internal` plan value so a future billing system can enforce
paid developer access without changing the authentication format. See
[Developer API access](docs/DEVELOPER_API_ACCESS.md).

OpenAPI documentation is available at:

- `/api/schema/` — machine-readable OpenAPI schema
- `/api/docs/` — interactive Swagger UI

The schema and documentation routes remain public; they describe the API but do
not bypass authentication on the data endpoints.

The current implementation uses Django REST Framework's built-in OpenAPI
generator because it is compatible with the project's Django 6.1 / DRF 3.18
stack. DRF has deprecated its built-in generator in favor of third-party
schema packages, so this should be revisited when a replacement officially
supports the current framework versions.

## CORS configuration

CORS is restrictive by default.

For local development only, all origins can be enabled in `.env`:

```dotenv
DJANGO_CORS_ALLOW_ALL_ORIGINS=true
```

For an explicit allowlist instead:

```dotenv
DJANGO_CORS_ALLOWED_ORIGINS=https://example.com,https://app.example.com
```

Do not enable all origins in production.

## Production deployment

The checked-in Compose configuration is optimized for local development. See
[Production deployment](docs/DEPLOYMENT.md) for required secret handling,
HTTPS/cookie settings, HSTS guidance, and trusted reverse-proxy configuration.

## Development process

See:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Coding standards](docs/CODING_STANDARDS.md)
- [Sprint process](docs/SPRINTS.md)
- [Product roadmap](docs/ROADMAP.md)
- [Prioritized backlog](docs/BACKLOG.md)
- [Production deployment](docs/DEPLOYMENT.md)
- [Developer API access](docs/DEVELOPER_API_ACCESS.md)

## Customer branding

Each independent installation can configure its product name and company name
and a hexadecimal accent color from Django admin under **Installation branding**. Add the configuration once,
then edit it as needed. Without a saved configuration the product defaults to
Project Tracker. The tracker layout and API documentation page use the saved
identity. Only administrators with the appropriate model permissions can edit it.

Administrators can upload or clear PNG logos (512 KiB maximum) and favicons (64 KiB maximum), with dimensions up to 2048 by 2048. Images are stored in the database and served from the application origin; no external hosting is required. Uploads are checked for PNG headers, dimensions and size, not fully decoded. Back up the database to preserve branding assets.

The administration form shows a saved branding preview. Select **Reset branding** and save to restore the default product name and accent color, clear the company name, and remove both uploaded images. Reset cannot be combined with new image uploads.

The OpenAPI schema title also reflects the saved product name on each request. The Django administration header and sign-in screens use the saved product name. The admin header and API sign-in page also display the configured logo when available.

Password recovery is available at `/account/password-reset/` and from API sign-in. It uses Django's standard expiring single-use tokens and customer-branded email subject and body. Configure a working Django email backend and trusted HTTPS host before exposing recovery in production; SMTP delivery is not configured by this feature. The confirmation page does not disclose whether an account exists.

White-label work is ongoing: additional theme controls,
notification delivery configuration, exports, and
third-party branding/licensing review remain in the roadmap.

## Django admin

The Django admin at `/admin/` provides searchable and filterable management
screens for trackers, contacts, delivery-team contacts, comments, and updates.
Tracker administration includes relationship filters, keyword selection, and
date navigation. Maturity models are also registered in admin.

## Health monitoring

A public operational health check is available at:

```text
/health/
```

A healthy application returns HTTP `200` with:

```json
{
  "status": "ok",
  "database": "ok"
}
```

If the database probe fails, the endpoint returns HTTP `503`. This endpoint is
intended for container health checks, load balancers, Uptime Kuma, and similar
monitoring systems; it does not expose application data or bypass API
authentication.

## Continuous integration

GitHub Actions installs dependencies, verifies Django system checks and
migrations, applies migrations, and runs the test suite on pull requests and
pushes to `master`. Docker-related changes are also validated by the Docker
workflow.
