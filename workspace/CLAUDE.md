# Środowisko PyAnsys + MCP (Docker Sandbox)

- Działasz w odizolowanym kontenerze Docker. Katalog projektu to `/workspace`, a katalog plików symulacji to `/workspace/sim`.
- Środowisko Python 3.12 znajduje się w `/home/node/.venv` (zarządzane przez `uv`).
- Ansys Fluent działa na hoście Windows z katalogiem roboczym ustawionym na `workspace\sim`.
- Do szybkich operacji korzystaj z narzędzi serwera MCP `pyansys-fluent`. Gdy piszesz własne skrypty PyFluent, odczytuj `ip:port` (linia 1) oraz `password` (linia 2) z `/workspace/sim/server_info.txt` i wywołuj `connect_to_fluent(ip=..., port=..., password=..., certificates_folder="/workspace/certs", allow_remote_host=True)`. Nie uruchamiaj `launch_fluent()`.
- Ważne rozróżnienie ścieżek: skrypty Pythona w kontenerze zapisują wykresy i dane do `/workspace/sim/nazwa_pliku`, natomiast sam solver Fluent (działający na Windowsie w folderze `sim`) przy wczytywaniu i zapisie siatek lub przypadków (`.msh`, `.cas.h5`, `.dat.h5`) oczekuje ścieżek względnych, np. `"model.cas.h5"`, a nie ścieżki linuksowej `/workspace/sim/...`.