FROM python:3.13-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml poetry.lock ./

# Build-time deps
RUN apt-get update \
  && apt-get install -y --no-install-recommends build-essential \
  && rm -rf /var/lib/apt/lists/*

# Install Python deps into a dedicated venv
ENV VIRTUAL_ENV=/opt/venv
RUN python -m venv $VIRTUAL_ENV
ENV PATH=$VIRTUAL_ENV/bin:$PATH

# ENV for poetry https://python-poetry.org/docs/configuration/#using-environment-variables
# make poetry create the virtual environment in the project's root, it gets named `.venv`
# and do not ask any interactive question
ENV POETRY_HOME=$VIRTUAL_ENV/bin \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_NO_INTERACTION=1 \
    POETRY_VERSION=2.3.2

# # Prepend poetry and venv to path
RUN pip install --upgrade pip && pip install poetry==$POETRY_VERSION
ENV PATH=$POETRY_HOME/:${PATH}

# Update poetry to latest version
RUN $POETRY_HOME/poetry self update

WORKDIR /stream
ADD . /stream

RUN poetry install



FROM builder AS runtime

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Runtime deps
RUN apt-get update \
  && apt-get install -y --no-install-recommends ca-certificates \
  && rm -rf /var/lib/apt/lists/*

COPY --from=builder $VIRTUAL_ENV $VIRTUAL_ENV
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

# App code
COPY . /app

# Data directory for SQLite file
RUN mkdir -p /data

# Make migration and migrate SQLite DB
RUN alembic revision --autogenerate -m "init database" && alembic upgrade head

CMD ["python", "main.py"]
