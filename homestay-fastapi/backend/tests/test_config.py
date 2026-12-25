"""Start-up behaviour, checked in a fresh interpreter so env vars apply."""
import os
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]


def _run(code, cwd, **env):
    full_env = {k: v for k, v in os.environ.items()
                if k not in ("PAYMENT_MODE", "STRIPE_SECRET_KEY")}
    full_env.update(PYTHONPATH=str(BACKEND), **env)
    return subprocess.run([sys.executable, "-c", code], cwd=cwd, env=full_env,
                          capture_output=True, text=True)


def test_real_payment_mode_without_a_key_refuses_to_start(tmp_path):
    # Silently falling back to the stub would confirm bookings for free.
    res = _run("import app.services.payment_service", tmp_path,
               PAYMENT_MODE="real", STRIPE_SECRET_KEY="")
    assert res.returncode != 0
    assert "STRIPE_SECRET_KEY" in res.stderr


def test_dotenv_file_is_loaded(tmp_path):
    (tmp_path / ".env").write_text("PAYMENT_MODE=from-dotenv\n")
    res = _run("from app.config import settings; print(settings.PAYMENT_MODE)", tmp_path)
    assert res.stdout.strip() == "from-dotenv", res.stderr
