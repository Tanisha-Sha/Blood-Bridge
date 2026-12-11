FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

# Compile sqlite3.c as C, then link with C++ files
RUN gcc -O2 -c sqlite3.c -lpthread -ldl -o sqlite3.o
RUN g++ -std=c++17 main.cpp donor.cpp request.cpp database.cpp sqlite3.o -lpthread -ldl -o blood_donor_app

EXPOSE 10000
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-10000} --workers 1 --threads 2 --timeout 60 --preload app:app"]
