FROM python:3.10-slim

WORKDIR /app

# Install dependencies first for Docker caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy everything else
COPY . .

# Hugging Face Spaces strictly requires exposing port 7860
EXPOSE 7860

# Run FastAPI server on 7860
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]