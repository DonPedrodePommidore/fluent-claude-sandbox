FROM node:22-bookworm-slim

# 1. Pakiety systemowe: Git, narzędzia sieciowe oraz biblioteki OpenGL/X11 dla ansys-fluent-visualization (PyVista/VTK)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    ca-certificates \
    libgl1 \
    libegl1 \
    libxrender1 \
    libxcursor1 \
    libxinerama1 \
    libgomp1 \
    xvfb \
    && rm -rf /var/lib/apt/lists/*

# 2. Instalacja Claude Code
RUN npm install -g @anthropic-ai/claude-code

# 3. Pobranie binariów uv / uvx
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 4. Utworzenie katalogu roboczego z uprawnieniami dla użytkownika 'node' (przed przełączeniem USER)
RUN mkdir -p /workspace /home/node/.claude && chown -R node:node /workspace /home/node

# 5. Przejście na nieuprzywilejowanego użytkownika 'node' (UID 1000)
USER node
WORKDIR /workspace

# 6. Konfiguracja uv: środowisko wirtualne poza montowanym katalogiem /workspace
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/home/node/.venv \
    PATH="/home/node/.venv/bin:$PATH"

# 7. Instalacja interpretera Python 3.12
RUN uv python install 3.12

# 8. Deterministyczna instalacja zależności z uv.lock (warstwa cache'owana)
RUN --mount=type=cache,target=/home/node/.cache/uv,uid=1000,gid=1000 \
    --mount=type=bind,source=workspace/pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=workspace/uv.lock,target=uv.lock \
    uv sync --frozen --no-install-project

CMD ["claude"]