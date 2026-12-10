FROM python:3.12-slim

WORKDIR /app

# Primero las dependencias: si no cambian, Docker reutiliza esta capa
# y el build es mucho más rápido.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Render (y otros servicios) indican el puerto con la variable PORT.
ENV PORT=8000
EXPOSE 8000

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT}"]
