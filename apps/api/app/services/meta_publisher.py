"""Meta Graph API publishing — Instagram + Facebook.

Instagram Content Publishing flow:
  1. POST /{ig-user-id}/media       (creation_id, video_url + caption)
  2. poll /{creation_id}?fields=status_code until FINISHED
  3. POST /{ig-user-id}/media_publish  (creation_id)
"""
from __future__ import annotations
import asyncio
import httpx

GRAPH = "https://graph.facebook.com/v20.0"


class MetaPublishError(Exception):
    pass


async def publish_instagram_reel(ig_user_id: str, access_token: str, video_url: str, caption: str) -> str:
    async with httpx.AsyncClient(timeout=60.0) as client:
        create = await client.post(
            f"{GRAPH}/{ig_user_id}/media",
            params={
                "media_type": "REELS",
                "video_url": video_url,
                "caption": caption,
                "access_token": access_token,
            },
        )
        if create.status_code >= 400:
            raise MetaPublishError(create.text)
        creation_id = create.json()["id"]

        # poll
        for _ in range(60):
            await asyncio.sleep(5)
            status = await client.get(f"{GRAPH}/{creation_id}", params={"fields": "status_code", "access_token": access_token})
            sc = status.json().get("status_code")
            if sc == "FINISHED":
                break
            if sc in ("ERROR", "EXPIRED"):
                raise MetaPublishError(f"creation status {sc}: {status.text}")
        else:
            raise MetaPublishError("creation timed out")

        publish = await client.post(
            f"{GRAPH}/{ig_user_id}/media_publish",
            params={"creation_id": creation_id, "access_token": access_token},
        )
        if publish.status_code >= 400:
            raise MetaPublishError(publish.text)
        return publish.json()["id"]


async def publish_facebook_video(page_id: str, page_access_token: str, video_url: str, description: str) -> str:
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            f"{GRAPH}/{page_id}/videos",
            params={"file_url": video_url, "description": description, "access_token": page_access_token},
        )
        if resp.status_code >= 400:
            raise MetaPublishError(resp.text)
        return resp.json().get("id", "")
