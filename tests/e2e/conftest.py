import os
import secrets
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def base_url():
    """Start a fresh test database and give Playwright the site's URL."""
    project_name = f"capstone-e2e-{secrets.token_hex(6)}"
    environment = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("COMPOSE_")
        and key not in {"WEB_PORT", "DB_PASSWORD", "MYSQL_ROOT_PASSWORD"}
    }

    with TemporaryDirectory(prefix="capstone-e2e-") as directory:
        env_file = Path(directory) / "test.env"
        env_file.write_text(
            "WEB_PORT=0\n"
            f"DB_PASSWORD={secrets.token_hex(24)}\n"
            f"MYSQL_ROOT_PASSWORD={secrets.token_hex(24)}\n",
            encoding="utf-8",
        )
        compose = [
            "docker", "compose", "--ansi", "never",
            "--file", str(PROJECT_ROOT / "compose.yaml"),
            "--env-file", str(env_file),
            "--project-name", project_name,
        ]

        def run_compose(*args, capture_output=False, timeout=120):
            return subprocess.run(
                [*compose, *args],
                cwd=PROJECT_ROOT,
                env=environment,
                text=True,
                capture_output=capture_output,
                check=True,
                timeout=timeout,
            )

        try:
            run_compose("up", "--build", "--wait", "--wait-timeout", "120", timeout=600)
            address = run_compose("port", "web", "80", capture_output=True).stdout.strip()
            host, _, port = address.rpartition(":")
            if host != "127.0.0.1" or not port.isdigit() or not 1 <= int(port) <= 65535:
                raise RuntimeError(f"Expected a local test port, got {address!r}")
            yield f"http://{address}/testwsqlnew/"
        finally:
            run_compose("down", "--volumes", "--rmi", "local")
