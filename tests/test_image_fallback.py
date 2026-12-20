import importlib.util
import io
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from PIL import Image

spec = importlib.util.spec_from_file_location(
    "image_fallback", Path(__file__).resolve().parents[1] / "image_fallback.py"
)
fallback = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fallback)


def png_bytes(image):
    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


class CompressionTests(unittest.TestCase):
    def test_bounded_and_decodable(self):
        source = png_bytes(Image.effect_noise((512, 512), 100).convert("RGB"))
        result = fallback.compress_image(source, 12000)
        self.assertLessEqual(len(result), 12000)
        with Image.open(io.BytesIO(result)) as image:
            self.assertEqual(image.format, "JPEG")
            image.load()

    def test_animated_rejected(self):
        out = io.BytesIO()
        a = Image.new("RGB", (8, 8), "red")
        b = Image.new("RGB", (8, 8), "blue")
        a.save(out, format="GIF", save_all=True, append_images=[b], duration=100)
        with self.assertRaises(ValueError):
            fallback.compress_image(out.getvalue())

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            fallback.compress_image(b"", 0)


class DownloadTests(unittest.IsolatedAsyncioTestCase):
    async def test_download_and_cap(self):
        source = png_bytes(Image.new("RGB", (32, 32), "red"))
        transport = httpx.MockTransport(lambda request: httpx.Response(200, content=source))
        async with httpx.AsyncClient(transport=transport) as client:
            result = await fallback.download_and_compress(client, "https://example.test/image")
            self.assertLessEqual(len(result), fallback.MAX_SEND_BYTES)
            with patch.object(fallback, "MAX_SOURCE_BYTES", 10):
                with self.assertRaises(ValueError):
                    await fallback.download_and_compress(client, "https://example.test/image")


if __name__ == "__main__":
    unittest.main()
