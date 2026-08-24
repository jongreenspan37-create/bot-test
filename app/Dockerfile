FROM python:3.11-slim

WORKDIR /var/www/html

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8080

CMD ["python3", "-u", "app.py"]
