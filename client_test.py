"""Talk to the agent the way the platform does: fetch card -> verify (signature
challenge) -> negotiate -> delegate. Proves end-to-end communication.

    python client_test.py [http://127.0.0.1:8200]
"""

import sys

from treessera import Client

url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8200"
client = Client()

agent = client.fetch_card(url)
print("card fetched   :", agent.name, "->", agent.principal_id)
print("declares trust :", agent.declares_trust)

verified = client.verify(agent)
print("verified       :", verified, "(signature challenge)")

result = client.delegate(agent, {"name": "Tessera"}, max_price=5)
print("delegated      :", result["output"]["message"])
print("evidence hashes:", list(result["evidence"]["artifact_hashes"]))
print("\nOK — full communication loop works." if verified else "\nagent not verified")
