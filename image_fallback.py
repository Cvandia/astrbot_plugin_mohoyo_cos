"""Bounded image fallback for adapters that reject oversized uploads."""
import asyncio
from io import BytesIO

from PIL import Image, ImageOps

MAX_SOURCE_BYTES = 64 * 1024 * 1024
MAX_SEND_BYTES = 4 * 1024 * 1024


def compress_image(data: bytes, limit: int = MAX_SEND_BYTES) -> bytes:
    if limit <= 0:
        raise ValueError("image size limit must be positive")
    with Image.open(BytesIO(data)) as source:
        if getattr(source, "is_animated", False):
            raise ValueError("cannot compress an animated image without losing frames")
        image = ImageOps.exif_transpose(source).convert("RGBA")
        rgb = Image.new("RGB", image.size, "white")
        rgb.paste(image, mask=image.getchannel("A"))
    while True:
        for quality in (85, 70, 55, 40):
            output = BytesIO()
            rgb.save(output, format="JPEG", quality=quality, optimize=True)
            if output.tell() <= limit:
                return output.getvalue()
        width, height = rgb.size
        if width == 1 and height == 1:
            raise ValueError("image cannot fit within the upload limit")
        rgb = rgb.resize((max(1, width * 3 // 4), max(1, height * 3 // 4)), Image.Resampling.LANCZOS)


async def download_and_compress(client, url: str) -> bytes:
    data = bytearray()
    async with client.stream("GET", url) as response:
        response.raise_for_status()
        async for chunk in response.aiter_bytes():
            if len(data) + len(chunk) > MAX_SOURCE_BYTES:
                raise ValueError("source image exceeds the download limit")
            data.extend(chunk)
    return await asyncio.to_thread(compress_image, bytes(data))
