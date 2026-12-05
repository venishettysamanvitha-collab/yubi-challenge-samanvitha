FROM python:3.14.10-slim
WORKDIR /app
COPY . .
ENV PYTHONPATH=src
CMD ["sh", "-c", "python -m unittest -v && python -m auditor && python -m auditor.benchmark"]
