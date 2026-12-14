# Środowisko PyAnsys + MCP (Docker Sandbox)

- Działasz w odizolowanym kontenerze Docker. Twój katalog roboczy to `/workspace`.
- Środowisko wirtualne Python 3.12 znajduje się w `/home/node/.venv` (aktywne domyślnie w `PATH`, zarządzane przez `uv`). Jeśli dodajesz nowe pakiety przez `uv add`, `UV_PROJECT_ENVIRONMENT` automatycznie zainstaluje je w `/home/node/.venv`.
- Ansys Fluent działa poza kontenerem (na hoście) i nasłuchuje po gRPC pod adresem z `FLUENT_HOST` (`host.docker.internal`) lub na porcie wskazanym w pliku `server_info.txt` w `/workspace`.
- Nigdy nie wywołuj `launch_fluent()` — zawsze używaj `connect_to_fluent()` lub skonfigurowanego serwera MCP.