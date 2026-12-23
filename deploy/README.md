# Running hazbrief in a container

The server usually runs over stdio, started by an MCP client on the same machine (the README's "Run"
section). This page is about the other way: one container that serves it over HTTP.

**It has no authentication and is for local use.** Do not put it on a network as it is. What a
hosted route would need first is listed in [`docs/SECURITY.md`](../docs/SECURITY.md) section 10.

## What is here

| Path | What |
|---|---|
| [`Dockerfile`](../Dockerfile), at the repository root | the one image: the server alone, without the brief application |
| [`manifest.yaml`](../manifest.yaml), at the repository root | an example Cloud Foundry manifest with no route; not deployed |
| [`models/scichem/NOTICE`](models/scichem/NOTICE) | the notices of SCICHEM, the engine the recorded dense-gas runs were made with; the engine is not included |

## Build and run

From the repository root:

```bash
cp .env.example .env            # then set CENSUS_API_KEY in .env for the population tools
docker build -t hazbrief .
docker run --rm -p 127.0.0.1:8080:8080 --env-file .env hazbrief
```

The server answers MCP at `http://localhost:8080/mcp`, with a health check at `/health` and its
version at `/version`. `-p 127.0.0.1:8080:8080` publishes the port on this machine only; keep the
address in it.

## How it chooses HTTP

The entry point is `src/hazbrief/app.py`, the same code as over stdio:

- `PORT` (the image sets 8080) or `DATABRICKS_APP_PORT`: HTTP on that port;
- `MCP_TRANSPORT=streamable-http`: HTTP on `MCP_HOST` and `MCP_PORT`;
- otherwise stdio.

`MCP_HOST` is `127.0.0.1` unless it is set. The image sets `0.0.0.0` inside its own network, so that
the published port can reach the server. A request whose `Host` is not a loopback name or listed in
`MCP_ALLOWED_HOSTS` is refused.

Never commit `.env`: it holds your key, and `.gitignore` leaves it out.
