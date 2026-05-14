"""Unit-level checks for brand profiler without hitting Ollama or DB."""
import asyncio
from unittest.mock import AsyncMock, patch
import pytest

from app.services import scraper


def test_palette_extraction_handles_empty_bytes():
    assert scraper.extract_palette_from_image_bytes(b"") == []


@pytest.mark.asyncio
async def test_fetch_website_handles_invalid_url():
    result = await scraper.fetch_website("")
    assert result["text"] == ""
    assert result["og_image"] is None


@pytest.mark.asyncio
async def test_fetch_palette_no_image():
    assert await scraper.fetch_palette(None) == []
    assert await scraper.fetch_palette("") == []


def test_imports_compose_cleanly():
    """Boot-time smoke: agents + routers import without side effects."""
    from app.agents import brand_profiler, brief_generator, qa_validator, caption_writer
    from app.routers import onboarding, billing, content, editor, admin, analytics
    assert callable(brand_profiler.run)
    assert callable(brief_generator.run)
    assert hasattr(onboarding, "router")
