FROM python:3.11-slim

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ ./src/

# Create database directory
RUN mkdir -p src/database

# Expose port
EXPOSE 5003

# Run the application
CMD ["python", "src/main.py"]

