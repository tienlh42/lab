# Django + PostgreSQL + Redis + Celery (Docker Compose)

## Run

```bash
docker compose up --build
```

App: http://localhost:8000/health/

## Create superuser

```bash
docker compose exec web python manage.py createsuperuser
```

## Services

- `web`: Django + Gunicorn
- `db`: PostgreSQL
- `redis`: Redis
- `celery_worker`: Celery worker
- `celery_beat`: Celery beat scheduler

## Notes

- Environment variables are in `.env` (copied from `.env.example`).
- Celery beat includes sample task `core.tasks.sample_task` running every minute.