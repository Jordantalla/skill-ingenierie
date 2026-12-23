from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    db_path: str
    host: str = "127.0.0.1"
    port: int = 8000
    trust_proxy: bool = False

    max_body_bytes: int = 64 * 1024
    socket_timeout_s: float = 10
    max_connections: int = 64

    session_ttl_s: int = 12 * 3600

    # Échecs de connexion tolérés par fenêtre, puis 429.
    login_window_s: int = 15 * 60
    login_max_per_account: int = 10   # par couple (IP, email)
    login_max_per_ip: int = 100
    # Créations d'association par IP.
    signup_window_s: int = 3600
    signup_max_per_ip: int = 30
