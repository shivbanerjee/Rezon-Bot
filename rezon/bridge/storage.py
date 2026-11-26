from __future__ import annotations

import asyncio
import json
import re
from datetime import date, datetime
from time import perf_counter
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import asyncpg

from rezon.config.config import storage as StorageConfig
from rezon.console.logging import logger

_pool: asyncpg.Pool | None = None
_pool_lock = asyncio.Lock()
_ddl_lock = asyncio.Lock()
_storage_settings = StorageConfig()
_IDENT = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
_RETRY_ERRORS = (
    asyncpg.exceptions.ConnectionDoesNotExistError,
    asyncpg.exceptions.InterfaceError,
    asyncpg.exceptions.CannotConnectNowError,
    ConnectionResetError,
    OSError,
)


def ident(name: str) -> str:
    """Safely quote a table / column identifier."""
    if not _IDENT.match(name):
        raise ValueError(f'Invalid identifier: {name}')
    return f'"{name}"'


def _json_default(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    raise TypeError(f'Cannot serialize {type(value)!r}')


def dumps(value) -> str:
    return json.dumps(value, default=_json_default)


def _clean_dsn(dsn: str) -> str:
    """Neon strings often carry channel_binding=require, which asyncpg rejects."""
    parts = urlsplit(dsn)
    query = [(k, v) for k, v in parse_qsl(parts.query) if k.lower() != 'channel_binding']
    if not any(k.lower() == 'sslmode' for k, _ in query):
        query.append(('sslmode', 'require'))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))


async def _init_connection(connection: asyncpg.Connection) -> None:
    await connection.set_type_codec('jsonb', encoder=dumps, decoder=json.loads, schema='pg_catalog')


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        async with _pool_lock:
            if _pool is None:
                if not _storage_settings.uri:
                    raise RuntimeError('NEON_DATABASE_URL is missing in .env')
                _pool = await asyncpg.create_pool(
                    dsn=_clean_dsn(_storage_settings.uri),
                    min_size=1,
                    max_size=_storage_settings.pool_size,
                    init=_init_connection,
                    statement_cache_size=0,  # works with Neon pooled (pgbouncer) endpoints
                    max_inactive_connection_lifetime=60,  # Neon suspends idle computes
                    command_timeout=30,
                    timeout=30,
                )
                logger.info('Connected to Neon storage')
    return _pool


async def _run(method: str, query: str, *args):
    for attempt in (1, 2):
        pool = await get_pool()
        try:
            return await getattr(pool, method)(query, *args)
        except _RETRY_ERRORS as error:
            if attempt == 2:
                raise
            logger.warning(f'Neon connection dropped, retrying: {error}')
            await asyncio.sleep(0.5)


async def execute(query: str, *args):
    return await _run('execute', query, *args)


async def fetch(query: str, *args):
    return await _run('fetch', query, *args)


async def fetchrow(query: str, *args):
    return await _run('fetchrow', query, *args)


async def fetchval(query: str, *args):
    return await _run('fetchval', query, *args)


async def ensure_counters() -> None:
    await execute(
        'CREATE TABLE IF NOT EXISTS "__counters__" ('
        'name TEXT NOT NULL, scope TEXT NOT NULL, value BIGINT NOT NULL DEFAULT 0, '
        'PRIMARY KEY (name, scope))'
    )


async def get_connection():
    return await get_pool()


async def release_connection(_connection=None):
    return None


async def close_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


async def ping() -> float:
    start = perf_counter()
    await fetchval('SELECT 1')
    return round((perf_counter() - start) * 1000, 2)
