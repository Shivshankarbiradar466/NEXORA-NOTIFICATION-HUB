web: gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 4 run:app
worker: celery -A celery_worker.celery worker --loglevel=INFO
beat: celery -A celery_worker.celery beat --loglevel=INFO
