FROM python:3.11-slim

WORKDIR /app

# 关键：关闭 stdout 缓冲，保证日志实时输出到 docker compose logs
ENV PYTHONUNBUFFERED=1

COPY app.py /app/app.py

EXPOSE 8000

CMD ["python", "app.py"]
