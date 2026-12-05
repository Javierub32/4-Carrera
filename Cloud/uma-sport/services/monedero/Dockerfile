# Etapa 1: instala las dependencias con uv en un entorno virtual
FROM docker.io/library/python:3.13-slim AS build
RUN pip install --no-cache-dir uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# Etapa 2: imagen final, solo con el entorno virtual, el código y las migraciones
FROM docker.io/library/python:3.13-slim
WORKDIR /app
COPY --from=build /app/.venv /app/.venv
COPY alembic.ini ./
COPY migrations ./migrations
COPY app ./app
ENV PATH="/app/.venv/bin:$PATH"
ENV PORT=8000
EXPOSE 8000
# Sin privilegios de root dentro del contenedor
USER nobody
# Factor VII: el puerto llega por la variable PORT. Factor IX: «exec» hace que uvicorn
# reciba SIGTERM directamente y cierre de forma ordenada. Las migraciones NO se aplican
# aquí: son un proceso de administración aparte (factor XII), ver docker-compose.yml
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --root-path /api"]
