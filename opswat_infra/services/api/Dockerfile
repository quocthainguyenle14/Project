FROM python:3.9-slim

WORKDIR /app
RUN pip install --no-cache-dir fastapi uvicorn boto3

COPY main.py .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
