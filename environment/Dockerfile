FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copy only application code and data, exclude solution/ and tests/
COPY app/ /app/
COPY data/ /app/

# Set executable permissions for scripts
RUN chmod +x /app/analyze.py && \
    pip install --no-cache-dir pytest

CMD ["/bin/bash"]