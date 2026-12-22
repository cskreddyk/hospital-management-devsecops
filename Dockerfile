FROM node:22-alpine AS ui
WORKDIR /ui
COPY web/ .
RUN npm install --ignore-scripts && npm run build
FROM python:3.15-slim
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY api/main.py .
COPY --from=ui /ui/dist dist
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000","--no-access-log"]
