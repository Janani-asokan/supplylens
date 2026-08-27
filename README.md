# SupplyLens

SupplyLens is a graph-powered supply-chain resilience application. It helps operations teams see the hidden suppliers, materials, facilities, and disruption risks behind each product - then discover qualified alternatives before a disruption becomes a shortage.

The application includes three complete workflows: a portfolio risk overview, a filterable whole-network explorer, and a supplier-outage scenario lab that calculates downstream product impact and qualified mitigation coverage directly from graph traversals.

![SupplyLens dashboard](docs/screenshots/dashboard.png)

![Product impact analysis](docs/screenshots/product-impact.png)

## Why a graph database?

Supply chains are networks, not tables. A product depends on materials supplied by companies operating facilities in regions exposed to changing risks. Questions such as "which products are indirectly affected by a drought at an upstream chip supplier?" require recursive joins and increasingly complex SQL as more tiers are added. In a graph, the question is a direct traversal across named relationships, remains readable as the network grows, and can return the explanation path alongside the result.

CognoDB is a natural fit because it speaks openCypher over Bolt and works with the official Neo4j driver. SupplyLens uses parameterized Cypher exclusively; user input is never interpolated into query strings.

## Data model

```mermaid
graph LR
  P[Product] -->|REQUIRES| M[Material]
  P -->|ASSEMBLED_AT| F[Facility]
  S[Supplier] -->|SUPPLIES| M
  S -->|OPERATES| F
  M -->|EXPOSED_TO| R[Risk]
  F -->|EXPOSED_TO| R
```

Each node has a stable `id` and relevant business properties. Relationships are directional and typed. Unique constraints on every node label make the seed process idempotent.

## Main graph queries

- **Portfolio exposure:** traverses `Product -> Material/Facility -> Risk` to count indirect exposure and derive a product-level severity.
- **Impact analysis:** follows multiple two-hop and three-hop paths from a selected product to upstream suppliers and risks, returning the path used to explain every result.
- **Alternative sourcing:** finds suppliers connected to the same required materials, excludes direct assembly relationships, and ranks candidates by reliability and lead time. This variable network query is awkward to maintain with recursive relational joins.
- **Network exploration:** projects all typed business relationships into a single explainable topology that users can filter by entity class.
- **Supplier disruption simulation:** removes a selected supplier conceptually, traverses material and facility dependencies, and measures alternative coverage at a user-selected reliability threshold.

The complete, parameterized queries live in [`server/app/db/queries.py`](server/app/db/queries.py).

## Architecture

```text
client/                  React + TypeScript UI
  src/api/               Typed HTTP boundary
  src/components/        Reusable presentation components
  src/pages/             Dashboard and impact workflows
server/
  app/api/               FastAPI routes and dependency wiring
  app/core/              Configuration, logging, errors
  app/db/                Driver lifecycle, repository, Cypher
  app/models/            Validated response contracts
  app/services/          Business mapping and graph projection
  scripts/seed.py        Idempotent realistic seed data
```

The API keeps routing, business logic, and database access separate. It uses an async connection pool, bounded timeouts, read transactions, typed response validation, restricted CORS, and consistent errors. The UI includes responsive layouts plus loading, empty, disconnected, and retry states.

## Run locally

Prerequisites: Python 3.11+, Node.js 20+, and a CognoDB Cloud instance.

1. Create a free account at [CognoDB Cloud](https://console.cognodb.com/signup).
2. Create a free `c0` instance and save the generated password immediately; it is shown only once.
3. Copy `.env.example` to `.env` and set:

   ```env
   NEO4J_URI=bolt+s://<instance-id>.databases.cognodb.cloud
   NEO4J_USERNAME=cognodb
   NEO4J_PASSWORD=<saved-password>
   ```

4. Install, seed, and run the API:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r server/requirements-dev.txt
   python server/scripts/seed.py
   uvicorn app.main:app --app-dir server --reload
   ```

5. In another terminal, run the UI:

   ```bash
   cd client
   npm install
   npm run dev
   ```

Open `http://localhost:5173`. API documentation is available at `http://localhost:8000/docs` outside production.

## Production deployment

The root `Dockerfile` builds the frontend and serves it with the API as a non-root user. The hosted demo is public by default, while production still requires encrypted database connectivity and explicit host configuration. Set these hosting secrets:

```env
APP_ENV=production
NEO4J_URI=bolt+s://<instance-id>.databases.cognodb.cloud
NEO4J_USERNAME=cognodb
NEO4J_PASSWORD=<rotated-database-password>
CORS_ORIGINS=https://supplylens.example.com
ALLOWED_HOSTS=supplylens.example.com
BASIC_AUTH_ENABLED=false
```

To protect a private deployment, set `BASIC_AUTH_ENABLED=true` and provide both `BASIC_AUTH_USERNAME` and `BASIC_AUTH_PASSWORD`. Build and run with:

```bash
docker build -t supplylens .
docker run --env-file .env -p 8000:8000 supplylens
```

Deploy this image to Render, Railway, Fly.io, or another container host and keep the CognoDB instance running for reviewers. Never place credentials in build arguments or commit `.env`.

### Deploying to Vercel

The repository also includes a Vercel Python ASGI entry point and Vite routing configuration. Import the GitHub repository into Vercel without changing the root directory. Add all production variables shown above in **Project Settings -> Environment Variables**, then deploy. `client/.env.production` makes browser API calls use the same Vercel origin, while `/api/*` is routed to the FastAPI function. Vercel's Python runtime supports FastAPI as an ASGI application; the Dockerfile remains available for container platforms.

### Production checklist

- Use the CognoDB `bolt+s://` URI so traffic is encrypted.
- Set `CORS_ORIGINS` to the exact deployed origin.
- Terminate HTTPS at the hosting platform and enable its health checks against `/api/v1/health`.
- Rotate the database password if it was ever shared or logged.
- Review platform logs and alert on repeated HTTP 503 responses.
- Run the CI checks and create a fresh seed before recording the demo.

### Built-in production safeguards

- Optional HTTP Basic access control can protect private deployments; secrets are compared in constant time when enabled.
- API requests are rate-limited per client, with `429` and `Retry-After` responses.
- Every graph query has a server-side timeout and all values remain parameterized.
- Portfolio results use validated, bounded pagination parameters to prevent unbounded reads.
- The dashboard uses a short, concurrency-safe cache to protect the free database tier.
- Health checks return HTTP `503` when CognoDB is unavailable.
- Host validation, HSTS, CSP, clickjacking protection, MIME protection, and restrictive browser permissions are enabled.
- Every response receives a request ID and structured request timing is logged.
- The container runs as a non-root user with a read-only filesystem in Compose.
- CI audits Python and production npm dependencies, builds the container, and blocks high/critical container vulnerabilities.
- Dependabot checks application dependencies and GitHub Actions weekly.

Rate limiting and caching are process-local, which is appropriate for the single-container assignment deployment. A multi-instance deployment should replace them with a shared Redis-backed implementation. Database backups, password rotation, alert routing, DNS, and TLS termination remain responsibilities of CognoDB and the selected hosting platform.

## Quality checks

```bash
ruff check server
PYTHONPATH=server pytest server/tests
cd client && npm run lint && npm run build
```

GitHub Actions runs the same checks on every push and pull request.

## Demo walkthrough

For the required short recording: open the portfolio overview, point out the active disruptions, choose **Aurora Phone X**, explain the multi-hop dependency graph and exposure paths, then show the qualified alternative suppliers. A 60-90 second recording is enough to demonstrate the complete flow.
