FROM python:3.11-slim

WORKDIR /app

RUN pip install flask psycopg2-binary requests flask-cors

COPY app.py .

EXPOSE 5002

CMD ["python", "app.py"]
