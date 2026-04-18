FROM mcr.microsoft.com/playwright/python:v1.42.0-jammy

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN playwright install chromium

COPY . .

# Scraper usually runs as workers or via API triggers
# For demo, we leave it ready for execution
CMD ["python", "-m", "app.engine"]
