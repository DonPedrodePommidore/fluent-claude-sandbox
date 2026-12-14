# PyAnsys + Claude Code (Izolowana piaskownica Docker)

Środowisko uruchomieniowe pozwalające na bezpieczną automatyzację symulacji **Ansys Fluent** za pomocą agenta **Claude Code** oraz ekosystemu **PyAnsys / MCP**.

Cały agent AI, interpreter Pythona 3.12 (`uv`) oraz narzędzia do analizy i wizualizacji danych działają wewnątrz odizolowanego kontenera Docker. Dzięki temu **Claude Code nie ma dostępu do dysku gospodarza** (poza jednym wydzielonym katalogiem `workspace/`), a z lokalnie zainstalowanym solverem Ansys Fluent komunikuje się wyłącznie po sieci za pomocą protokołu **gRPC**.

## Architektura i model bezpieczeństwa

```text
[ Kontener Docker: claude-pyansys ]                 [ Komputer gospodarza (Host) ]
┌─────────────────────────────────────────┐         ┌────────────────────────────┐
│  Claude Code (CLI / MCP)                │         │                            │
│  Python 3.12 + ansys-fluent-core        │ ──gRPC─►│  Ansys Fluent (Solver)     │
│  ansys-fluent-visualization (PyVista)   │ (port)  │  Licencja Ansys            │
│                                         │         │                            │
│  Widoczny katalog: /workspace ◄─────────┼─────────┼─► ./workspace (jedyny      │
│  Środowisko .venv: /home/node/.venv     │         │     udostępniony folder)   │
└─────────────────────────────────────────┘         └────────────────────────────┘
```

* **Izolacja systemu plików:** Kontener działa na koncie nieuprzywilejowanego użytkownika (`node`) i widzi wyłącznie zawartość podkatalogu `./workspace`. Twoje prywatne dokumenty, klucze SSH czy inne dyski są całkowicie niedostępne dla agenta.
* **Powtarzalne środowisko Python (`uv`):** Zależności są zamrożone w `workspace/uv.lock`. Środowisko wirtualne instaluje się wewnątrz kontenera w `/home/node/.venv` (`UV_PROJECT_ENVIRONMENT`), dzięki czemu montowanie wolumenu `./workspace` nie nadpisuje zainstalowanych pakietów.
* **Headless rendering 3D:** Obraz zawiera biblioteki OpenGL/X11 (`libgl1`, `xvfb`), co umożliwia generowanie wizualizacji wyników w `ansys-fluent-visualization` / `PyVista` bez środowiska graficznego.

---

## Struktura repozytorium

```text
fluent-claude-sandbox/
├── .dockerignore           # Wyklucza ciężkie pliki CFD i .venv z kontekstu budowania
├── .gitignore              # Chroni przed wysłaniem .env, server_info.txt i siatek na GitHub
├── Dockerfile              # Definicja obrazu (Node 22 + Claude Code + uv + Python 3.12)
├── docker-compose.yaml     # Konfiguracja wolumenów, sieci i zmiennych środowiskowych
├── README.md               # Dokumentacja projektu
└── workspace/              # JEDYNY katalog współdzielony między hostem a kontenerem
    ├── .mcp.json           # Konfiguracja serwerów MCP dla Claude Code
    ├── CLAUDE.md           # Instrukcje architektoniczne i zasady gRPC dla agenta
    ├── pyproject.toml      # Lista zależności Pythona
    └── uv.lock             # Dokładne wersje pakietów
```

---

## Wymagania wstępne

1. **Docker Desktop** (Windows / macOS) lub **Docker Engine + Docker Compose** (Linux).
2. **Ansys Fluent** zainstalowany lokalnie wraz z dostępem do serwera licencji.
3. Konto **Anthropic** (subskrypcja Claude Pro/Max do logowania przez przeglądarkę lub klucz `ANTHROPIC_API_KEY`).

---

## Szybki start (krok po kroku)

### 1. Pobranie repozytorium
```bash
git clone <adres-twojego-repozytorium>
cd fluent-claude-sandbox
```

### 2. (Opcjonalnie) Konfiguracja klucza API
Jeśli korzystasz z klucza API zamiast logowania przez przeglądarkę (OAuth), utwórz w katalogu głównym plik `.env`:
```env
ANTHROPIC_API_KEY=sk-ant-...
```
*(Plik `.env` jest ignorowany przez Gita i nie trafi do repozytorium).*

### 3. Zbudowanie obrazu kontenera
```bash
docker compose build
```

### 4. Uruchomienie lokalnego Ansys Fluent w trybie serwera gRPC
Otwórz terminal na swoim komputerze bezpośrednio w podkatalogu **`workspace/`** (dzięki temu ścieżki robocze Fluenta i kontenera będą spójne) i uruchom solver bez GUI:

```bash
cd workspace
fluent 3ddp -gu -sifile=server_info.txt
```
*(Alternatywnie, w zależności od wersji Ansysa, możesz wymusić stały port flagą `-grpc -port=50055`).*

Plik `server_info.txt` (zawierający port oraz token połączenia gRPC) pojawi się automatycznie w folderze `workspace/` i będzie od razu widoczny wewnątrz kontenera.

### 5. Uruchomienie izolowanego Claude Code
W drugim oknie terminala, w katalogu głównym projektu (`fluent-claude-sandbox/`), uruchom kontener:

```bash
docker compose run --rm claude-pyansys
```

* Przy pierwszym uruchomieniu dokończ autoryzację konta Claude (dane sesji zapiszą się w trwałym wolumenie Dockera `claude-config`).
* Wpisz `/mcp` w oknie czatu Claude Code, aby zweryfikować status podłączonych serwerów MCP.

---

## Dodawanie nowych bibliotek Pythona

Wewnątrz uruchomionego kontenera (lub przez Claude Code) możesz instalować kolejne pakiety standardowym poleceniem `uv`:

```bash
uv add nazwa-pakietu
```

Pliki `workspace/pyproject.toml` oraz `workspace/uv.lock` zaktualizują się automatycznie na Twoim dysku, a same biblioteki trafią bezpośrednio do `/home/node/.venv` w kontenerze. Aby utrwalić je w obrazie na stałe, uruchom ponownie `docker compose build`.

---

## Rozwiązywanie problemów

* **`Connection refused` / `Deadline Exceeded` przy łączeniu z Fluentem:**
  * Upewnij się, że zapora sieciowa (Windows Defender Firewall / `ufw`) zezwala procesowi `fluent` na połączenia przychodzące z sieci lokalnej / podsieci Dockera (`host.docker.internal`).
  * Na systemie Linux, jeśli Fluent nasłuchuje wyłącznie na `127.0.0.1`, możesz dodać `network_mode: "host"` w `docker-compose.yaml` (zachowując pełną izolację systemu plików).
* **Brak dostępu do siatek `.cas.h5` / `.msh`:**
  * Umieść wszystkie pliki geometrii, siatek i wyników wewnątrz katalogu `workspace/` — kontener nie widzi plików znajdujących się poza tym folderem.