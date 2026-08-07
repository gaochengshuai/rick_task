FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copy only application code and data, exclude solution/ and tests/
COPY app/ /app/
COPY data/ /app/

# Create directory for Harbor verifier logs
RUN mkdir -p /logs/verifier

# Set executable permissions for scripts and install dependencies using Tsinghua mirror
RUN chmod +x /app/analyze.py && \
    pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple pytest

CMD ["/bin/bash"]
