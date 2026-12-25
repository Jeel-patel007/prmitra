import time
from pathlib import Path
import httpx
import jwt
from . import config

API = "https://api.github.com"

def client(installation_id: int) -> httpx.Client:
    now = int(time.time())
    token = jwt.encode({"iat": now - 60, "exp": now + 540, "iss": config.APP_ID},
                       Path(config.KEY_PATH).read_text(), algorithm="RS256")
    r = httpx.post(f"{API}/app/installations/{installation_id}/access_tokens",
                   headers={"Authorization": f"Bearer {token}"})
    r.raise_for_status()
    return httpx.Client(base_url=API, timeout=30,
                        headers={"Authorization": f"Bearer {r.json()['token']}"})
