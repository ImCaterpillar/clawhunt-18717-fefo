FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY workspace /app/workspace
COPY assets /app/assets
WORKDIR /app/workspace
ENV DJANGO_SETTINGS_MODULE=config.settings DATABASE_URL=postgresql://wms:wms@db:5432/wms
CMD ["python","manage.py","runserver","0.0.0.0:8000"]
