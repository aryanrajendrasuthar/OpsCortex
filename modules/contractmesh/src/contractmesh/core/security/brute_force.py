"""Per-email login backoff, tighter and more targeted than the general
IP/identity-based rate limit on the auth blueprint — a single email being
guessed repeatedly should be blocked even if the attempts come from many IPs.
"""

from contractmesh.core.redis import get_redis

_MAX_ATTEMPTS = 5
_WINDOW_SECONDS = 15 * 60


async def record_failed_login(email: str) -> None:
    redis = get_redis()
    key = f"login_fail:{email.lower()}"
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, _WINDOW_SECONDS)


async def is_locked_out(email: str) -> bool:
    redis = get_redis()
    count = await redis.get(f"login_fail:{email.lower()}")
    return count is not None and int(count) >= _MAX_ATTEMPTS


async def clear_failed_logins(email: str) -> None:
    redis = get_redis()
    await redis.delete(f"login_fail:{email.lower()}")
