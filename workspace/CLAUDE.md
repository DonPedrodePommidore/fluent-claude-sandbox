# Środowisko PyAnsys + MCP (Docker Sandbox)

- Działasz w odizolowanym kontenerze Docker. Twój główny katalog roboczy to `/workspace`, natomiast dedykowany katalog na pliki symulacji to `/workspace/sim`.
- Środowisko wirtualne Python 3.12 znajduje się w `/home/node/.venv` (aktywne domyślnie w `PATH`, zarządzane przez `uv`). Jeśli dodajesz nowe pakiety przez `uv add`, `UV_PROJECT_ENVIRONMENT` automatycznie zainstaluje je w `/home/node/.venv`.
- Ansys Fluent działa poza kontenerem (na hoście) i nasłuchuje po gRPC pod adresem z `FLUENT_HOST` (`host.docker.internal`) oraz na porcie i z hasłem zapisanymi w pliku `/workspace/sim/server_info.txt`.
- Nigdy nie wywołuj `launch_fluent()` — zawsze łącz się z działającą instancją przez `connect_to_fluent()` lub skonfigurowany serwer MCP.
- Wszystkie pliki CFD (`.cas.h5`, `.dat.h5`, `.msh`, `.trn`) oraz wygenerowane wykresy i wizualizacje 3D odczytuj i zapisuj wyłącznie w `/workspace/sim/`, aby zachować porządek w głównym katalogu `/workspace`.