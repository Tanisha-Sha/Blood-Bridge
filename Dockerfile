FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

RUN gcc -O2 -c sqlite3.c -lpthread -ldl -o sqlite3.o
RUN g++ -std=c++17 main.cpp donor.cpp request.cpp database.cpp sqlite3.o -lpthread -ldl -o blood_donor_app

EXPOSE 8080
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 1 --timeout 30 app:app"]
