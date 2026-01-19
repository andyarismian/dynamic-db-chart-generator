FROM python:3.11-slim

# Install dependencies for llama-cpp-python
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir torch==2.2.0 --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r requirements.txt

# Install watchfiles untuk hot reload
RUN pip install watchfiles

# Copy application code
COPY . .

# Create models directory (model akan di-mount dari host)
RUN mkdir -p /app/models

# Expose port
EXPOSE 8000

# Run application with hot reload
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--reload-include=*.py"]
