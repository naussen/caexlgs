"""Autenticação de uso único para o acesso visitante do POMELO."""

import hmac
import os
from pathlib import Path
from typing import Mapping


DEFAULT_LOGIN = "visitante"
DEFAULT_PASSWORD = "visitante"
VISITOR_STATE_ENV = "POMELO_VISITOR_STATE_PATH"


def load_credentials(
    secrets: Mapping[str, str] | None = None,
    environ: Mapping[str, str] | None = None,
) -> tuple[str, str]:
    """Carrega credenciais de Secrets, ambiente ou defaults temporários."""
    secrets = secrets or {}
    environ = os.environ if environ is None else environ

    login = secrets.get("POMELO_LOGIN") or environ.get("POMELO_LOGIN") or DEFAULT_LOGIN
    password = (
        secrets.get("POMELO_PASSWORD")
        or environ.get("POMELO_PASSWORD")
        or DEFAULT_PASSWORD
    )
    return str(login), str(password)


def verify_credentials(
    login: str,
    password: str,
    expected_login: str,
    expected_password: str,
) -> bool:
    """Compara as duas partes sem revelar qual campo divergiu."""
    login_matches = hmac.compare_digest(
        str(login).encode("utf-8"), str(expected_login).encode("utf-8")
    )
    password_matches = hmac.compare_digest(
        str(password).encode("utf-8"), str(expected_password).encode("utf-8")
    )
    return login_matches and password_matches


def visitor_state_path(environ: Mapping[str, str] | None = None) -> Path:
    """Retorna o arquivo persistente que registra o consumo do login."""
    environ = os.environ if environ is None else environ
    configured_path = environ.get(VISITOR_STATE_ENV)
    if configured_path:
        return Path(configured_path).expanduser()
    return Path(__file__).with_name(".visitor_login_used")


def consume_one_time_access(state_path: str | Path) -> bool:
    """Consome o acesso uma única vez, inclusive entre processos concorrentes."""
    marker = Path(state_path)
    try:
        marker.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return False
    except OSError:
        return False

    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as marker_file:
            marker_file.write("consumido\n")
    except OSError:
        try:
            marker.unlink(missing_ok=True)
        except OSError:
            pass
        return False
    return True
