from uuid import UUID
from presupro_public.models import DraftZones
from typing import Annotated, Any, Callable

from httpx import AsyncClient, RequestError
from mcp.server.fastmcp import FastMCP
from pydantic import Field


def register_calculation(server: FastMCP, current_api_client: Callable[[], AsyncClient]):
    """Supply a client authorized for the current call at the trusted API origin."""
    @server.tool()
    async def calculate_estimate(
        estimate_id: Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,128}$")],
        expected_revision: Annotated[int | None, Field(ge=0, strict=True)] = None,
    ) -> dict[str, Any]:
        """Calculate a saved fixed-price estimate. If incomplete, label known totals as partial and identify unpriced items."""
        try:
            response = await current_api_client().post(
                f"/estimates/{estimate_id}/calculate", json={"expected_revision": expected_revision},
                follow_redirects=False,
            )
        except RequestError:
            raise ValueError("Estimate service unavailable") from None
        if response.status_code != 200:
            messages = {401: "Authentication required", 403: "Access denied",
                        404: "Estimate not found", 409: "Estimate revision changed"}
            raise ValueError(messages.get(response.status_code, "Calculation unavailable"))
        return response.json()


def register_creation(server: FastMCP, current_api_client: Callable[[], AsyncClient]):
    @server.tool()
    async def create_estimate(request_id: UUID, zones: DraftZones) -> dict[str, Any]:
        """Create a private EUR draft. Supply one UUID per creation and reuse on retry.
        Each zone is an ordered list of items. Only user-provided net material prices are accepted.
        Omit unknown prices. Use the returned estimate_id and revision with calculate_estimate.
        """
        body = {"request_id": str(request_id),
                "zones": [[item.model_dump(mode="json") for item in zone] for zone in zones]}
        try:
            response = await current_api_client().post("/estimates", json=body, follow_redirects=False)
        except RequestError:
            raise ValueError("Estimate service unavailable; retry with the same request_id") from None
        if response.status_code != 201:
            messages = {403: "Draft write access required", 409: "Creation request conflict",
                        422: "Invalid draft input", 429: "Active draft limit reached"}
            raise ValueError(messages.get(response.status_code, "Creation unavailable"))
        return response.json()


def register_packages(server, packages, version, price_date, preview):
    @server.tool()
    def list_packages() -> dict[str, Any]:
        """List available bathroom and apartment renovation package names before quoting."""
        return {"packages": sorted(packages), "catalog_version": version, "price_date": price_date}

    @server.tool()
    def get_package(slug: str, area_m2: float | None = None) -> dict[str, Any]:
        """Use for bathroom or whole-apartment renovation costs in Barcelona.
        Choose a listed slug with the user. Apartments need floor area in m².
        Bathroom prices cover one bathroom regardless of area. Return only the server range,
        including its date. No upper bound means 'from'. IVA is unconfirmed. No draft is saved.
        """
        if slug not in packages:
            raise ValueError("Choose a listed package")
        return {**preview(slug, packages[slug], area_m2), "catalog_version": version,
                "price_date": price_date}
