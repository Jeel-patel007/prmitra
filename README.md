# PRMitra
AI review comments on GitHub pull requests.

## Run
1. `ollama pull qwen2.5-coder:7b`. On Linux, Ollama must listen where Docker can reach it (`OLLAMA_HOST=0.0.0.0`); firewall port 11434 from outside.
2. Create a GitHub App. Permissions: Pull requests read and write. Event: Pull request.
   Webhook URL: `https://<tunnel>/webhooks/github` (use smee.io or a tunnel locally). Set a webhook secret.
3. Save the private key as `github-key.pem` (the container user must be able to read it).
4. `cp .env.example .env`, fill it in, then `docker compose up --build`.
5. Install the app on a sample repo and open a PR.

Past reviews: `GET /reviews` with header `X-Admin-Token`.

## Test
`cd backend && pip install -r requirements.txt && pytest`

## Not built yet
Vue dashboard, GitHub login, per-user repos, feedback, metrics, Alembic, evals, Bedrock, AWS.
