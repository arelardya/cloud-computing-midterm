FROM python:3.11-alpine

# Set working directory
WORKDIR /app

# Ensure unbuffered python logs and set default env vars
ENV PYTHONUNBUFFERED=1 \
    PORT=5000 \
    DATA_DIR=/var/lib/backend_data

# Create data directory for volume mounting
RUN mkdir -p /var/lib/backend_data

# Copy backend application source
COPY app.py .

# Expose backend port
EXPOSE 5000

# Run backend service
CMD ["python", "app.py"]
