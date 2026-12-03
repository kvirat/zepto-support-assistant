FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY support_assistant/requirements-api.txt ./requirements-api.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements-api.txt

COPY main.py ./main.py
COPY support_assistant/__init__.py ./support_assistant/__init__.py
COPY support_assistant/src ./support_assistant/src
COPY support_assistant/docs ./support_assistant/docs

EXPOSE 7860

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
