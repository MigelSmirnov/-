"""ASGI application factory for the authenticated PresuPro MCP endpoint."""
from contextlib import asynccontextmanager, closing
from datetime import date
import asyncio
import hashlib
import sqlite3
from presupro_public.calculation import package_preview
import os
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException
from httpx import ASGITransport, AsyncClient
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from presupro_public.api import calculation_router, creation_router
from presupro_public.draft_repository import DraftRepository
from presupro_public.identity import DraftTokenVerifier
from presupro_public.mcp import register_calculation, register_creation, register_packages


def current_owner() -> str:
    token = get_access_token()
    if token is None or not token.subject or "drafts:read" not in token.scopes:
        raise HTTPException(403, "Draft read access required")
    return token.subject


def current_write_owner() -> str:
    owner = current_owner()
    if "drafts:write" not in get_access_token().scopes:
        raise HTTPException(403, "Draft write access required")
    return owner


def create_app(*, issuer: str, resource: str, public_key: str, owner_key: bytes, database: Path, catalog: Path | None = None):
    address = urlsplit(resource)
    if (address.scheme != "https" or not address.hostname or address.username is not None
            or address.path != "/mcp" or address.query or address.fragment
            or urlsplit(issuer).scheme != "https"):
        raise ValueError("Configure an HTTPS issuer and an HTTPS resource ending in /mcp")
    verifier = DraftTokenVerifier(issuer, resource, public_key, owner_key)
    repo = DraftRepository(database)
    router = calculation_router(current_owner, repo.load_active)
    creation = creation_router(current_write_owner, repo.create_once)
    api = FastAPI(routes=[*router.routes, *creation.routes])
    client = AsyncClient(transport=ASGITransport(app=api), base_url="https://presupro.internal")

    server = FastMCP("PresuPro", token_verifier=verifier, stateless_http=True, json_response=True,
                     auth=AuthSettings(issuer_url=issuer, resource_server_url=resource,
                                       required_scopes=["drafts:read"]),
                     transport_security=TransportSecuritySettings(
                         allowed_hosts=[address.netloc], allowed_origins=[f"https://{address.netloc}"]))
    register_calculation(server, lambda: client)
    register_creation(server, lambda: client)
    if catalog is not None:
        with closing(sqlite3.connect(catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            if db.execute("SELECT name FROM sqlite_master WHERE name NOT GLOB 'sqlite_*'").fetchall() != [("public_packages",)]:
                raise ValueError("Unexpected catalog schema")
            rows = db.execute("SELECT slug,low,high,price_date FROM public_packages ORDER BY slug").fetchall()
        allowed = {f"{kind}-{level}" for kind in ("bathroom", "reforma-integral")
                   for level in ("basic", "standard", "premium")}
        if len({r[3] for r in rows}) != 1 or len(set(r[0] for r in rows)) != len(rows):
            raise ValueError("Missing or inconsistent catalog")
        packages = {}
        for slug, low, high, stamp in rows:
            if (slug not in allowed or type(low) is not int or low <= 0 or
                    (high is not None and (type(high) is not int or high < low))):
                raise ValueError("Invalid package")
            packages[slug] = (low, high)
        register_packages(server, packages, hashlib.sha256(repr(rows).encode()).hexdigest(),
                          date.fromisoformat(rows[0][3]).isoformat(), package_preview)
    app = server.streamable_http_app()
    original_lifespan = app.router.lifespan_context

    async def cleanup():
        while True:
            await asyncio.sleep(3600)
            await asyncio.to_thread(repo.purge_expired)

    @asynccontextmanager
    async def with_client(app):
        async with client, original_lifespan(app):
            async with asyncio.TaskGroup() as group:
                task = group.create_task(cleanup())
                try:
                    yield
                finally:
                    task.cancel()

    app.router.lifespan_context = with_client
    return app


def from_environment():
    """Uvicorn --factory entry point. Key files are supplied by the operator."""
    return create_app(
        issuer=os.environ["PRESUPRO_ISSUER"],
        resource=os.environ["PRESUPRO_RESOURCE"],
        public_key=Path(os.environ["PRESUPRO_PUBLIC_KEY_FILE"]).read_text(),
        owner_key=Path(os.environ["PRESUPRO_OWNER_KEY_FILE"]).read_bytes(),
        catalog=Path(os.environ["PRESUPRO_CATALOG_DB"]) if os.getenv("PRESUPRO_CATALOG_DB") else None,
        database=Path(os.environ["PRESUPRO_DRAFT_DB"]),
    )
