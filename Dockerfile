# Runs on Hugging Face Spaces (port 7860) and Render (sets $PORT itself).
FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir fastapi uvicorn openai numpy
COPY rag ./rag
COPY app ./app
COPY docs ./docs
# Hugging Face runs containers as a non-root user
RUN useradd -m appuser && chown -R appuser /app
USER appuser
ENV PORT=7860
EXPOSE 7860
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
