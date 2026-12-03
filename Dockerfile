FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home flowtwin && chown -R flowtwin:flowtwin /app
USER flowtwin
ENV PORT=8080
EXPOSE 8080
CMD ["sh", "-c", "python -m flask --app app init-db && exec gunicorn app:app --bind 0.0.0.0:${PORT} --workers 2 --timeout 60"]
