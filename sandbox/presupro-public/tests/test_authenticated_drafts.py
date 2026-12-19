from decimal import Decimal
from pathlib import Path
import sys
import tempfile
import time
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import ASGITransport, AsyncClient
import jwt
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from presupro_public.draft_repository import DraftRepository
from presupro_public.identity import DraftTokenVerifier
from presupro_public.models import FixedLine
from presupro_public.runtime import create_app


class AuthenticatedDraftTests(unittest.IsolatedAsyncioTestCase):
    async def test_package_preview(self):
        from tools.project_packages import project
        catalog = self.database.with_name("catalog.sqlite3")
        project({"currency": "EUR", "packages": [
            dict(slug="bathroom-basic", visible_on_website=True, public_from=10,
                 price_mode="from", margin="PRIVATE"),
            dict(slug="reforma-integral-standard", visible_on_website=True,
                 public_from=20, public_to=30, price_mode="range"),
            dict(slug="bathroom-premium", visible_on_website=False)]}, catalog, "2026-01-01")
        self.assertNotIn(b"PRIVATE", catalog.read_bytes())
        self.app = create_app(database=self.database, catalog=catalog, **self.params)
        async with self.app.router.lifespan_context(self.app):
            async with self.client(self.token()) as client:
                async with streamable_http_client(self.url, http_client=client) as (reader, writer, _):
                    async with ClientSession(reader, writer) as session:
                        await session.initialize()
                        info = (await session.call_tool("list_packages", {})).structuredContent
                        self.assertEqual(len(info["packages"]), 2)
                        args = {"slug": "reforma-integral-standard"}
                        ask = await session.call_tool("get_package", args)
                        self.assertEqual(ask.structuredContent["required"], ["area_m2"])
                        result = await session.call_tool("get_package", dict(args, area_m2=2.5))
                        self.assertEqual(result.structuredContent["from"], "50.00")
                        self.assertEqual(result.structuredContent["to"], "75.00")
                        bath = await session.call_tool("get_package", {"slug": "bathroom-basic", "area_m2": 5})
                        self.assertEqual(bath.structuredContent["from"], "10.00")
                        self.assertIsNone(bath.structuredContent["to"])
                        denied = await session.call_tool("get_package", {"slug": "bathroom-premium"})
                        self.assertTrue(denied.isError)

    async def test_foreign_database_refused(self):
        import sqlite3
        from contextlib import closing
        path = self.database.with_name("other.sqlite3")
        with closing(sqlite3.connect(path)) as db:
            db.execute("CREATE TABLE projects(id TEXT)")
        before = path.read_bytes()
        with self.assertRaises(ValueError):
            DraftRepository(path)
        self.assertEqual(before, path.read_bytes())

    async def test_expiry_cleanup(self):
        repo = DraftRepository(self.database)
        self.assertEqual(repo.purge_expired(), 1)
        self.assertEqual(repo.purge_expired(), 0)
        async with self.app.router.lifespan_context(self.app):
            self.assertFalse((await self.calculate(self.token(), self.draft)).isError)

    async def asyncSetUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.database = Path(directory.name) / "drafts.sqlite3"
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        public_key = self.key.public_key().public_bytes(serialization.Encoding.PEM,
                                                        serialization.PublicFormat.SubjectPublicKeyInfo).decode()
        self.issuer = "https://issuer.example"
        self.url = "https://presupro.example/mcp"
        params = dict(issuer=self.issuer, resource=self.url, public_key=public_key, owner_key=b"x"*32)
        self.params = params
        verifier = DraftTokenVerifier(**params)
        owner = (await verifier.verify_token(self.token())).subject
        repository = DraftRepository(self.database)
        zones = [[FixedLine(Decimal(1), Decimal(100)), FixedLine(Decimal(1), None)]]
        self.draft = repository.create(owner, zones, expires_at=int(time.time()) + 600)
        self.expired = repository.create(owner, zones, expires_at=int(time.time()) - 1)
        self.app = create_app(database=self.database, **params)

    def token(self, **overrides):
        claims = dict(iss=self.issuer, aud=self.url, sub="alice", exp=int(time.time())+600,
                      scope="drafts:read", client_id="assistant")
        return jwt.encode({**claims, **overrides}, self.key, algorithm="RS256")

    def client(self, token):
        headers = {} if token is None else {"Authorization": f"Bearer {token}"}
        return AsyncClient(transport=ASGITransport(app=self.app), headers=headers)

    async def calculate(self, token, draft):
        async with self.client(token) as client:
            async with streamable_http_client(self.url, http_client=client) as (reader, writer, _):
                async with ClientSession(reader, writer) as session:
                    await session.initialize()
                    return await session.call_tool("calculate_estimate", {"estimate_id": draft})

    async def test_owner_foreign_and_expired_draft(self):
        async with self.app.router.lifespan_context(self.app):
            own = await self.calculate(self.token(), self.draft)
            self.assertFalse(own.isError)
            self.assertEqual(own.structuredContent["known_totals"]["gross"], "121.00")
            self.assertFalse(own.structuredContent["complete"])
            for token, draft in [(self.token(sub="bob"), self.draft), (self.token(), self.expired)]:
                result = await self.calculate(token, draft)
                self.assertTrue(result.isError)
                self.assertIn("Estimate not found", result.content[0].text)

    async def test_http_token_checks(self):
        async with self.app.router.lifespan_context(self.app):
            for token, expected in [(None, 401), (self.token(exp=1), 401),
                                    (self.token(aud="https://other.example"), 401),
                                    (self.token(iss="https://other.example"), 401),
                                    (self.token(scope="other"), 403)]:
                async with self.client(token) as client:
                    response = await client.post(self.url, json={})
                    self.assertEqual(response.status_code, expected)

    async def test_create_then_calculate(self):
        args = {"request_id": "c1aa89a1-2be2-4421-b143-1ab98c3ce681", "zones": [[
            {"kind": "material", "name": "Tile", "unit": "m2", "quantity": "2",
             "user_net_unit_price_eur": "50"},
            {"kind": "labor", "name": "Install", "unit": "h", "quantity": "1"}]]}
        async with self.app.router.lifespan_context(self.app):
            async with self.client(self.token(scope="drafts:read drafts:write")) as client:
                async with streamable_http_client(self.url, http_client=client) as (reader, writer, _):
                    async with ClientSession(reader, writer) as session:
                        await session.initialize()
                        created = await session.call_tool("create_estimate", args)
                        self.assertFalse(created.isError)
                        draft = created.structuredContent
                        replay = await session.call_tool("create_estimate", args)
                        self.assertEqual(replay.structuredContent, draft)
                        result = await session.call_tool("calculate_estimate", {
                            "estimate_id": draft["estimate_id"], "expected_revision": draft["revision"]})
                        self.assertEqual(result.structuredContent["known_totals"]["gross"], "121.00")
                        self.assertEqual(result.structuredContent["unpriced_items"], [
                            {"zone_index": 0, "item_index": 1, "reason": "missing_price"}])
                        args["zones"][0][0]["quantity"] = "3"
                        conflict = await session.call_tool("create_estimate", args)
                        self.assertTrue(conflict.isError)
                        self.assertIn("conflict", conflict.content[0].text)
                        args["zones"][0][1]["user_net_unit_price_eur"] = "50"
                        invalid = await session.call_tool("create_estimate", args)
                        self.assertTrue(invalid.isError)
                        del args["zones"][0][1]["user_net_unit_price_eur"]
            async with self.client(self.token()) as client:
                async with streamable_http_client(self.url, http_client=client) as (reader, writer, _):
                    async with ClientSession(reader, writer) as session:
                        await session.initialize()
                        denied = await session.call_tool("create_estimate", args)
                        self.assertTrue(denied.isError)
                        self.assertIn("write access required", denied.content[0].text)
