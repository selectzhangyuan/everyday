FROM python:3.11-slim

WORKDIR /app

# 注意：故意不在这里设 PYTHONUNBUFFERED=1，以便在 broken compose 中复现“日志消失”问题
COPY kg_api.py web_gateway.py /app/
