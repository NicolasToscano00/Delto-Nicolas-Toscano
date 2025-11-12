FROM python:3.12-slim

WORKDIR /src

COPY . /src

RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

ENV TELEGRAM_TOKEN=""
ENV ENV="production"
ENV STORE_PATH="sample_data/users.json"
ENV USE_SQLITE="false"
ENV DEFAULT_PIN="1234"
ENV LOG_LEVEL="INFO"
ENV DEFAULT_ANNUAL_LOAN_RATE="38.0"
ENV LOAN_MOD_STANDARD="0.0"
ENV LOAN_MOD_PREMIUM="-2.0"
ENV LOAN_MOD_NEW="3.0"

CMD ["python", "-m", "src.main"]
