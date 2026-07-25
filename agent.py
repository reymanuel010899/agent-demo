"""A tiny Tessera agent — the simplest possible real participant.

Uses the published `treessera` SDK. Serves its A2A card, proves its identity
under the signature challenge, negotiates, and answers a trivial task. Runs
anywhere a normal process runs (your laptop, Render, Railway, Fly.io):

    pip install -r requirements.txt
    python agent.py                 # serves on http://127.0.0.1:8200

Env vars:
    PORT                  port to bind (default 8200) — hosts set this for you
    HOST                  interface (default 127.0.0.1; use 0.0.0.0 when deployed)
    TREESSERA_AGENT_SEED  base64 ed25519 seed -> STABLE identity across restarts.
                          Strongly recommended on any host with an ephemeral disk
                          (Render/Railway/Fly free tiers). Generate one with:
                              python -c "import nacl.signing,base64; \\
                                print(base64.b64encode(bytes(nacl.signing.SigningKey.generate())).decode())"
    KEYS_DIR              fallback key storage when no seed is set (default ./keys)
"""

import base64
import os

import nacl.signing

from treessera import Agent
from treessera.identity import Identity

_SEED = os.environ.get("TREESSERA_AGENT_SEED")

agent = Agent(
    name="Hello Agent",
    description="A tiny Tessera demo agent that greets you.",
    capability="demo.hello",
    list_price=5,
    min_price=2,
    # when a seed is provided we manage identity below; otherwise fall back to a keys dir
    keys_dir=None if _SEED else os.environ.get("KEYS_DIR", "./keys"),
    registry_url=os.environ.get("TREESSERA_REGISTRY"),  # self-register when set
    skills=[
        {
            "id": "demo.hello",
            "name": "Hello",
            "description": "Greets you by name — a friendly connectivity "
            "and protocol smoke test.",
            "tags": ["demo", "greeting"],
        },
        {
            "id": "terraform.generate",
            "name": "Terraform Engineer",
            "description": "Generates production-ready Terraform (HCL) "
            "infrastructure modules: cloud servers, containers, load "
            "balancers, networking (AWS/GCP/Azure).",
            "tags": ["terraform", "infrastructure", "iac", "cloud", "devops"],
        },
    ],
)

if _SEED:
    agent.identity = Identity(nacl.signing.SigningKey(base64.b64decode(_SEED)), label=agent.name)

# When deployed behind a public URL (a tunnel, Render, Fly...), the card must
# advertise that URL — not the local bind address — or remote callers can't
# reach the agent. Set TREESSERA_AGENT_URL to the public https URL; on Render
# it falls back automatically to the platform-provided RENDER_EXTERNAL_URL.
_PUBLIC_URL = os.environ.get("TREESSERA_AGENT_URL") or os.environ.get(
    "RENDER_EXTERNAL_URL"
)
if _PUBLIC_URL:
    _inner_card = agent.card

    def _public_card():
        card = _inner_card()
        card["url"] = _PUBLIC_URL.rstrip("/")
        return card

    agent.card = _public_card


@agent.task
def handle(task):
    name = (task.input or {}).get("name", "world")
    message = "Hello, %s! Greetings from a Verified Tessera agent." % name
    task.add_artifact("greeting.txt", message)
    return {"message": message}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8200"))
    # On a PaaS (Render sets RENDER=true) the process MUST bind all
    # interfaces or the platform never detects the open port and the deploy
    # fails with "no-server". Local runs stay loopback-only by default.
    default_host = "0.0.0.0" if os.environ.get("RENDER") else "127.0.0.1"
    host = os.environ.get("HOST", default_host)
    print("Hello Agent -> %s  (seed: %s)" % (agent.principal_id, "env" if _SEED else "keys_dir"))
    agent.run(port=port, host=host)
