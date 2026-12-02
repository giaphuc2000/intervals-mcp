FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY intervals_mcp.py .
EXPOSE 7860
CMD ["python", "intervals_mcp.py"]