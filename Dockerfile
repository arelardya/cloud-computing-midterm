FROM python:3.11-alpine
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PORT=8000 DATA_DIR=/var/lib/backend_data
RUN mkdir -p /var/lib/backend_data
COPY app.py .
EXPOSE 8000
CMD ["python", "app.py"]
