FROM python:3.12-slim
WORKDIR /app
COPY offline_api.py fees.py init_db.py schema.sql seed.sql ./
EXPOSE 8000
CMD ["python", "offline_api.py"]
