# VeeamMCP

VeeamMCP exposes read-only backup and recovery information through MCP. The local Docker Compose stack runs VeeamMCP, a fake Veeam API with repeatable test data, and Open WebUI for chatting with models.

## Start the local stack

You need Docker with the Compose plugin and OpenSSL to generate a secret. From the project root, copy the template once and generate a random value:

```bash
cp .env.example .env
openssl rand -hex 32
```

Set `WEBUI_SECRET_KEY` in `.env` to the generated value. Leave the `VEEAM_*` settings at their template values to use the fake API. Keep `.env` private and do not commit it. Reuse the same secret across restarts.

```bash
docker compose config -q
docker compose up --build -d
docker compose ps
```

Open [http://localhost:3000](http://localhost:3000). Only Open WebUI is published to the host. The MCP server and fake API communicate over the Compose network, and Compose starts MCP after the fake API passes its health check.

## Configure Open WebUI

1. In the admin settings, add a server-side **Streamable HTTP MCP** connection with URL `http://mcp:8001/mcp`. No MCP authentication is configured for this local stack. Use `mcp`, not `localhost`: Open WebUI connects from inside Docker.
2. Under model connections, add each OpenAI-compatible provider with its API base URL and API key. Model connections are entered in the UI, not in the project's `.env` file.
3. Select a model, enable the Veeam tools for the chat, and apply the system prompt.

Try asking: “When did the last successful primary backup task for `vm-db` finish?” The fake data records **December 25, 2026 at 02:07:09 +01:00**.

## Stop or troubleshoot

- View logs with `docker compose logs -f fake-api mcp open-webui`. Press `Ctrl+C` to stop following the logs without stopping the containers.
- Stop the stack with `docker compose down`. This preserves the `open-webui-data` volume, which holds Open WebUI settings. `docker compose down -v` deletes it.