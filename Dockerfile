# Use a lightweight base image
FROM ubuntu:22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Install system dependencies including nsjail
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-dev \
    curl \
    wget \
    gnupg \
    software-properties-common \
    && rm -rf /var/lib/apt/lists/*

# Install nsjail
RUN wget -O - https://github.com/google/nsjail/releases/download/3.0.0/nsjail_3.0.0_amd64.deb > /tmp/nsjail.deb \
    && dpkg -i /tmp/nsjail.deb \
    && rm /tmp/nsjail.deb

# Create nsjail configuration
RUN mkdir -p /etc/nsjail
COPY nsjail.cfg /etc/nsjail.cfg

# Create a non-root user for running the application
RUN useradd -m -s /bin/bash appuser

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy application code
COPY app.py .

# Create necessary directories and set permissions
RUN mkdir -p /tmp/execution \
    && chown -R appuser:appuser /app \
    && chown -R appuser:appuser /tmp/execution

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Run the application
CMD ["python3", "app.py"] 