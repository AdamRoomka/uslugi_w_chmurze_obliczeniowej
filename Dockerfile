FROM python:3.12-slim
WORKDIR /app
COPY app/rules.py app/server.py app/version.py ./
USER 65534:65534
EXPOSE 8080
CMD ["python", "server.py"]
