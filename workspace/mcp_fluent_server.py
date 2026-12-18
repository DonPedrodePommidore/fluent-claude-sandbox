import contextlib
import json
import os
import sys
from pathlib import Path

import ansys.fluent.core as pyfluent
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("pyansys-fluent")

SERVER_INFO_PATH = Path(os.environ.get("FLUENT_SERVER_INFO", "/workspace/sim/server_info.txt"))
CERTS_DIR = os.environ.get("FLUENT_CERTS_DIR", "/workspace/certs")
SIM_DIR = Path(os.environ.get("FLUENT_SIM_DIR", "/workspace/sim"))

_solver = None


def _parse_server_info(path: Path) -> tuple[str, int, str]:
    if not path.exists():
        raise FileNotFoundError(
            f"Brak pliku {path}. Uruchom w konsoli TUI Fluenta: /server/start-server server_info.txt"
        )
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(lines) < 2 or ":" not in lines[0]:
        raise ValueError(f"Nieprawidłowy format pliku {path}.")
    ip, port_str = lines[0].rsplit(":", 1)
    return ip.strip(), int(port_str.strip()), lines[1]


def get_solver():
    global _solver
    with contextlib.redirect_stdout(sys.stderr):
        if _solver is not None:
            try:
                _solver.get_fluent_version()
                return _solver
            except Exception:
                _solver = None

        ip, port, password = _parse_server_info(SERVER_INFO_PATH)
        _solver = pyfluent.connect_to_fluent(
            ip=ip,
            port=port,
            password=password,
            certificates_folder=CERTS_DIR,
            allow_remote_host=True,
        )
        return _solver


@mcp.tool()
def fluent_status() -> str:
    """Sprawdza połączenie gRPC z Ansys Fluent, zwraca wersję solvera, adres IP:port oraz liczbę rdzeni."""
    ip, port, _ = _parse_server_info(SERVER_INFO_PATH)
    solver = get_solver()
    with contextlib.redirect_stdout(sys.stderr):
        version = str(solver.get_fluent_version())
        try:
            nprocs = solver.rp_vars("parallel/nprocs")
        except Exception:
            nprocs = "nieznana"
    return f"Połączono z Ansys Fluent {version} ({ip}:{port}), liczba rdzeni: {nprocs}"


@mcp.tool()
def list_sim_files() -> list[str]:
    """Zwraca listę plików symulacji dostępnych w katalogu /workspace/sim."""
    if not SIM_DIR.exists():
        return []
    return sorted(
        p.name for p in SIM_DIR.iterdir() if p.is_file() and p.name != "server_info.txt"
    )


@mcp.tool()
def run_tui_command(command: str) -> str:
    """Wykonuje polecenie TUI w aktywnej sesji Ansys Fluent (dla plików używaj nazw względnych wobec folderu sim)."""
    solver = get_solver()
    with contextlib.redirect_stdout(sys.stderr):
        if hasattr(solver, "execute_tui"):
            result = solver.execute_tui(command)
        elif hasattr(solver, "scheme"):
            result = solver.scheme.eval(f"(ti-menu-load-string {json.dumps(command)})")
        else:
            result = solver.scheme_eval.scheme_eval(f"(ti-menu-load-string {json.dumps(command)})")
    return f"Wykonano TUI: {command}\nWynik: {result}"


if __name__ == "__main__":
    mcp.run(transport="stdio")