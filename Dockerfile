FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt requirements-production.txt ./
RUN pip install torch==2.16.0 torchvision==0.29.2 --index-url https://download.pytorch.org/whl/cpu && pip install -r requirements-production.txt
COPY . .
ENV DJANGO_SETTINGS_MODULE=visiondesk.production VISIONDESK_DATA_DIR=/data
CMD ["sh", "start-production.sh"]
