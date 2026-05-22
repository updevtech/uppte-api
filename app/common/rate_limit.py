from collections import defaultdict, deque
from collections.abc import Callable
from time import monotonic

from fastapi import HTTPException, Request, status

AttemptBucket = dict[str, deque[float]]
attempts: AttemptBucket = defaultdict(deque)


def rate_limit(max_attempts: int, window_seconds: int) -> Callable[[Request], None]:
    def dependency(request: Request) -> None:
        client_host = request.client.host if request.client else "unknown"
        key = f"{client_host}:{request.url.path}"
        now = monotonic()
        bucket = attempts[key]

        while bucket and now - bucket[0] > window_seconds:
            bucket.popleft()

        if len(bucket) >= max_attempts:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Muitas tentativas. Tente novamente em alguns minutos.",
            )

        bucket.append(now)

    return dependency
