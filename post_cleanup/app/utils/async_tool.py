# -------------------------------------------------------------
# Async Tools
# -------------------------------------------------------------
# Provides:
#   - run_async(coroutine)     : run an async function from sync code
#   - async_sleep(seconds)     : async equivalent of time.sleep()
#   - gather(*coroutines)      : optional async parallel run
# -------------------------------------------------------------

import asyncio


def run_async(coro):
    """Run an async coroutine inside sync Flask environment."""
    return asyncio.get_event_loop().run_until_complete(coro)


async def async_sleep(seconds):
    """Async sleep, used for non-blocking tasks."""
    await asyncio.sleep(seconds)


async def gather(*coroutines):
    """Run multiple async tasks concurrently."""
    return await asyncio.gather(*coroutines)
