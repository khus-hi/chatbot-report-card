# The practice chatbot's API. The model itself runs in Ollama, in its own container.
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY practice_bot practice_bot
RUN useradd --create-home bot
USER bot
EXPOSE 8000
CMD ["uvicorn", "api:app", "--app-dir", "practice_bot", "--host", "0.0.0.0", "--port", "8000"]
