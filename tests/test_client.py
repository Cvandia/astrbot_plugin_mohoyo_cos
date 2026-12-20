import asyncio
from unittest.mock import AsyncMock

import httpx
import pytest
from astrbot_plugin_mohoyo_cos.mihoyo_cos import (
    HoyoClient,
    MiyousheError,
    game_name,
    image_urls,
)


@pytest.mark.parametrize(
    ("kind", "game", "endpoint", "key", "extra"),
    [
        ("热门", "原神", "getForumPostList", "list", {"is_hot": "true"}),
        ("最新", "原神", "getForumPostList", "list", {"sort_type": "1"}),
        ("日榜", "原神", "getImagePostList", "list", {"type": "1", "gids": "2"}),
        ("周榜", "大别野", "getImagePostList", "list", {"type": "2", "gids": "5"}),
        ("月榜", "原神", "getImagePostList", "list", {"type": "3"}),
        ("精品", "崩坏3", "forumGoodPostFullList", "posts", {"gids": "1"}),
        ("搜索", "星穹铁道", "searchPosts", "posts", {"keyword": "甘雨", "size": "20"}),
        ("搜索", "绝区零", "searchPosts", "posts", {"keyword": "甘雨", "size": "20", "forum_id": "65", "gids": "8"}),
        ("日榜", "绝区零", "getImagePostList", "list", {"forum_id": "65", "gids": "8", "type": "1"}),
        ("热门", "绝区零", "getForumPostList", "list", {"forum_id": "65", "is_hot": "true"}),
    ],
)
async def test_endpoints(kind, game, endpoint, key, extra):
    calls = []

    def respond(request):
        calls.append(request)
        assert request.url.path.endswith(endpoint)
        for name, value in extra.items():
            assert request.url.params[name] == value
        return httpx.Response(
            200,
            json={
                "retcode": 0,
                "data": {
                    key: [
                        {
                            "post": {
                                "subject": "标题",
                                "images": [
                                    "https://example.org/a.jpg",
                                    "https://example.org/a.jpg",
                                ],
                            }
                        }
                    ]
                },
            },
        )

    client = HoyoClient(transport=httpx.MockTransport(respond))
    try:
        posts = await client.fetch(game, kind, "甘雨")
        assert posts[0].title == "标题"
        assert image_urls(posts) == ["https://example.org/a.jpg"]
        assert len(calls) == 1
    finally:
        await client.close()
    assert client.client.is_closed


@pytest.mark.parametrize(
    "body", [{"retcode": -1, "message": "blocked"}, {"data": {}}, {"data": None}, []]
)
async def test_api_errors(body):
    client = HoyoClient(transport=httpx.MockTransport(lambda _: httpx.Response(200, json=body)))
    try:
        with pytest.raises(MiyousheError):
            await client.fetch("原神")
    finally:
        await client.close()


def chunk_stream(error=None):
    async def chunks():
        for _ in range(4):
            yield b"a" * 65536
            if error is not None:
                raise error

    stream = AsyncMock(spec=httpx.AsyncByteStream)
    stream.__aiter__.side_effect = chunks
    return stream


async def test_streaming_download_and_skip(tmp_path):
    calls = []

    def respond(request):
        calls.append(request)
        if request.url.path == "/bad.jpg":
            return httpx.Response(404)
        return httpx.Response(200, stream=chunk_stream())

    client = HoyoClient(transport=httpx.MockTransport(respond))
    urls = [
        "https://example.org/good.jpg?x=1",
        "https://example.org/bad.jpg",
        "https://example.org/last.jpg",
    ]
    try:
        assert await client.download(urls, tmp_path) == (2, 1)
        assert len(list(tmp_path.glob("*.jpg"))) == 2
        assert all(path.stat().st_size == 4 * 65536 for path in tmp_path.iterdir())
        assert not list(tmp_path.glob("*.part"))
        assert await client.download(urls[:1], tmp_path) == (1, 0)
        assert len(calls) == 3
    finally:
        await client.close()


async def test_partial_download_removed(tmp_path):
    client = HoyoClient(
        transport=httpx.MockTransport(
            lambda _: httpx.Response(200, stream=chunk_stream(httpx.ReadError("connection lost")))
        )
    )
    try:
        assert await client.download(["https://example.org/a.jpg"], tmp_path) == (0, 1)
        assert not list(tmp_path.iterdir())
    finally:
        await client.close()


async def test_cancelled_download_removed(tmp_path):
    client = HoyoClient(
        transport=httpx.MockTransport(
            lambda _: httpx.Response(200, stream=chunk_stream(asyncio.CancelledError()))
        )
    )
    try:
        with pytest.raises(asyncio.CancelledError):
            await client.download(["https://example.org/a.jpg"], tmp_path)
        assert not list(tmp_path.iterdir())
    finally:
        await client.close()


@pytest.mark.parametrize(
    ("alias", "expected"),
    [("op", "原神"), ("崩坏3RD", "崩坏3"), ("dby", "大别野"), ("崩铁", "星穹铁道")],
)
def test_aliases(alias, expected):
    assert game_name(alias) == expected


@pytest.mark.parametrize(
    "images", ["https://example.org/image.jpg", [None], ["file:///etc/passwd"]]
)
async def test_invalid_images(images):
    client = HoyoClient(
        transport=httpx.MockTransport(
            lambda _: httpx.Response(200, json={"data": {"list": [{"post": {"images": images}}]}})
        )
    )
    try:
        with pytest.raises(MiyousheError):
            await client.fetch("原神")
    finally:
        await client.close()


@pytest.mark.parametrize(
    ("game", "gids", "keyword", "forum_id"),
    [
        ("崩坏3", "1", "角色cos", None),
        ("绝区零", "8", "角色", "65"),
        ("崩坏2", "3", "角色cos", None),
    ]
)
async def test_search_forum_and_keyword(game, gids, keyword, forum_id):
    def respond(request):
        assert request.url.params["gids"] == gids
        assert request.url.params.get("forum_id") == forum_id
        assert request.url.params["keyword"] == keyword
        return httpx.Response(200, json={"retcode": 0, "data": {"posts": []}})

    client = HoyoClient(transport=httpx.MockTransport(respond))
    try:
        assert await client.fetch(game, "搜索", "角色") == []
    finally:
        await client.close()


@pytest.mark.parametrize(
    ("alias", "expected"), [("ZZZ", "绝区零"), ("zzz", "绝区零"), ("崩二", "崩坏2")]
)
def test_upstream_aliases(alias, expected):
    assert game_name(alias) == expected
