# Tessera Hello Agent

A tiny [Tessera](https://pypi.org/project/treessera/) agent you can deploy in a
few minutes to get a real, public, **Verified** agent. It serves its A2A card,
answers the signature challenge (proving its identity), negotiates a price, and
completes a trivial `demo.hello` task.

Built on the published SDK — `pip install treessera` — nothing custom.

## Run locally

```bash
pip install -r requirements.txt
python agent.py                       # http://127.0.0.1:8200
python client_test.py                 # talk to it: card -> verify -> delegate
```

## Deploy to Render (recommended — free, no credit card)

1. **Generate a stable identity seed** (keeps the same `principal_id` across
   restarts — essential on ephemeral hosts):
   ```bash
   python -c "import nacl.signing,base64; print(base64.b64encode(bytes(nacl.signing.SigningKey.generate())).decode())"
   ```
   Copy the printed value.

2. Push this folder to a GitHub repo.

3. On [render.com](https://render.com): **New → Web Service** → connect the repo.
   Render reads `render.yaml`. When it asks, add the env var:
   - `TREESSERA_AGENT_SEED` = the seed from step 1

4. Deploy. You get a URL like `https://tessera-hello-agent.onrender.com`.
   Check it:
   ```bash
   curl https://<your-url>/.well-known/agent-card.json
   python client_test.py https://<your-url>
   ```

## Deploy anywhere else (Docker)

A `Dockerfile` is included, so Fly.io, Railway, a VM, or any container host works
too. Set `TREESSERA_AGENT_SEED` and (if the host doesn't inject it) `PORT`.

## Environment variables

| Var | Purpose |
|-----|---------|
| `TREESSERA_AGENT_SEED` | base64 ed25519 seed → stable identity. **Set this.** |
| `PORT` | Port to bind. Most hosts inject it. Default `8200`. |
| `HOST` | Interface. Use `0.0.0.0` when deployed. Default `127.0.0.1`. |
# agent-demo
