import analyzer


def test_package_imports() -> None:
    assert analyzer is not None


async def test_async_tests_work() -> None:
    # Proves pytest-asyncio is configured: the project is async throughout.
    assert True
