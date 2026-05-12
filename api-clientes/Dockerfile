FROM python:3.11-slim

WORKDIR /app

RUN pip install flask psycopg2-binary flask-cors

COPY app.py .

EXPOSE 5000

CMD ["python", "app.py"]
