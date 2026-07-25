FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# Bind to all interfaces; hosts set PORT. Provide TREESSERA_AGENT_SEED at runtime.
ENV HOST=0.0.0.0 \
    PORT=8080
EXPOSE 8080

CMD ["python", "agent.py"]
