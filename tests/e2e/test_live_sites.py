"""Live end-to-end tests for tripsite-api.

Gated behind `TRIPSITE_RUN_LIVE_E2E=1` so default CI runs (without network/secrets)
never hit external sites. Site-specific credential tests additionally skip cleanly
when `<SITE>_ID` / `<SITE>_PW` are not set.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from tripsite_api import BrowserSession, SUPPORTED_SITES, has_credentials

pytestmark = [
    pytest.mark.e2e,
    pytest.mark.skipif(
        os.environ.get("TRIPSITE_RUN_LIVE_E2E") != "1",
        reason="Set TRIPSITE_RUN_LIVE_E2E=1 to run live E2E tests",
    ),
]


async def test_live_browser_session_https_navigation_and_state_roundtrip(tmp_path: Path) -> None:
    """Keyless live E2E smoke test: verifies BrowserSession against a real HTTPS origin."""
    session = BrowserSession("yanolja", headless=True, state_dir=tmp_path)
    async with session:
        page = await session.new_page()
        try:
            response = await page.goto("https://example.com", wait_until="domcontentloaded")
            assert response is not None
            assert response.ok
            title = await page.title()
            assert "Example Domain" in title
        finally:
            await page.close()
        await session.save_storage_state()

    assert (tmp_path / "storage_state_yanolja.json").exists()


@pytest.mark.parametrize("site", SUPPORTED_SITES)
def test_live_site_credentials_gate(site: str) -> None:
    """Skip cleanly when per-site credentials are not configured."""
    if not has_credentials(site):
        pytest.skip(f"Credentials not configured for site={site!r}")
    pytest.skip(f"Concrete site adapter for {site!r} is not implemented yet")
