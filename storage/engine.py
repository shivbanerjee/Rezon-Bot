from __future__ import annotations

import ast
import hashlib
import json
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from rezon.bridge import storage as db
from rezon.console.logging import logger

NOW = object()


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_dt(value: Any) -> Any:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, str):
        text = value.strip().replace('Z', '+00:00')
        try:
            parsed = datetime.fromisoformat(text)
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
        except ValueError:
            return value
    return value


def _clean_document(document: dict[str, Any] | None, datetime_fields: set[str] | None = None) -> dict[str, Any] | None:
    if not document:
        return None
    cleaned = dict(document)
    for field_name in datetime_fields or ():
        if cleaned.get(field_name) is not None:
            cleaned[field_name] = _parse_dt(cleaned[field_name])
    return cleaned


def _clone_default(value: Any) -> Any:
    if value is NOW:
        return _utc_now()
    return deepcopy(value)


@dataclass(slots=True)
class CollectionStore:
    """Same interface as the old Mongo store, now backed by Neon (Postgres).

    Every collection is a table:  id BIGINT PRIMARY KEY, data JSONB
    """

    name: str
    defaults: dict[str, Any] = field(default_factory=dict)
    unique_sets: list[list[str]] = field(default_factory=list)
    json_fields: set[str] = field(default_factory=set)
    datetime_fields: set[str] = field(default_factory=set)
    sequence_fields: dict[str, list[str]] = field(default_factory=dict)
    update_cache: tuple[str, list[str]] | None = None
    delete_cache: tuple[str, list[str]] | None = None

    @property
    def table(self) -> str:
        return db.ident(self.name)

    async def prepare(self) -> None:
        async with db._ddl_lock:
            await db.ensure_counters()
            await db.execute(
                f'CREATE TABLE IF NOT EXISTS {self.table} (id BIGINT PRIMARY KEY, data JSONB NOT NULL)'
            )
            await self._create_index(
                f'CREATE INDEX IF NOT EXISTS {db.ident(self._short(f"{self.name}_data_gin"))} '
                f'ON {self.table} USING GIN (data jsonb_path_ops)'
            )
            for unique_fields in self.unique_sets:
                if not unique_fields:
                    continue
                for column in unique_fields:
                    db.ident(column)
                expr = ', '.join(f"(data->>'{column}')" for column in unique_fields)
                cond = ' AND '.join(f"data->>'{column}' IS NOT NULL" for column in unique_fields)
                index_name = self._short(f"{self.name}_{'_'.join(unique_fields)}_unique")
                await self._create_index(
                    f'CREATE UNIQUE INDEX IF NOT EXISTS {db.ident(index_name)} '
                    f'ON {self.table} ({expr}) WHERE {cond}'
                )
        logger.info(f'Database table {self.name} ready')

    async def insert(self, payload: dict[str, Any]) -> dict[str, Any] | None:
        incoming = self._filter_payload(payload)
        existing = await self._find_existing_unique(incoming)
        if existing:
            await self._trigger_update_hook(existing)
            return existing

        document = {key: _clone_default(value) for key, value in self.defaults.items()}
        for key, value in incoming.items():
            document[key] = self._coerce_value(key, value)

        for field_name, scope_fields in self.sequence_fields.items():
            if document.get(field_name) is None:
                scope = {scope_field: document.get(scope_field) for scope_field in scope_fields}
                document[field_name] = await self._next_sequence(f'{self.name}:{field_name}', scope)

        if document.get('id') is None:
            document['id'] = await self._next_sequence(f'{self.name}:id', {})
        document['id'] = int(document['id'])

        await db.execute(f'INSERT INTO {self.table} (id, data) VALUES ($1, $2::jsonb)', document['id'], document)
        result = await self.get({'id': document['id']})
        await self._trigger_update_hook(result)
        return result

    async def update(self, payload: dict[str, Any]) -> dict[str, Any] | None:
        incoming = self._filter_payload(payload)
        identifier = incoming.pop('id', None)
        if identifier is None:
            raise ValueError(f'{self.name}.update requires an id')

        update_data = {key: self._coerce_value(key, value) for key, value in incoming.items()}
        row = await db.fetchrow(
            f'UPDATE {self.table} SET data = data || $2::jsonb WHERE id = $1 RETURNING data',
            int(identifier),
            update_data,
        )
        cleaned = _clean_document(row['data'], self.datetime_fields) if row else None
        await self._trigger_update_hook(cleaned)
        return cleaned

    async def get(self, filters: dict[str, Any]) -> dict[str, Any] | None:
        prepared = self._build_filters(filters)
        row = await db.fetchrow(
            f'SELECT data FROM {self.table} WHERE data @> $1::jsonb ORDER BY id ASC LIMIT 1', prepared
        )
        return _clean_document(row['data'], self.datetime_fields) if row else None

    async def gets(self, filters: dict[str, Any]) -> list[dict[str, Any]]:
        prepared = self._build_filters(filters)
        rows = await db.fetch(f'SELECT data FROM {self.table} WHERE data @> $1::jsonb ORDER BY id ASC', prepared)
        return [_clean_document(row['data'], self.datetime_fields) for row in rows]

    async def delete(self, filters: dict[str, Any]) -> list[dict[str, Any]]:
        prepared = self._build_filters(filters)
        rows = await db.fetch(f'DELETE FROM {self.table} WHERE data @> $1::jsonb RETURNING id, data', prepared)
        documents = [
            _clean_document(row['data'], self.datetime_fields)
            for row in sorted(rows, key=lambda r: r['id'])
        ]
        for document in documents:
            await self._trigger_delete_hook(document)
        return documents

    async def get_all(self) -> list[dict[str, Any]]:
        rows = await db.fetch(f'SELECT data FROM {self.table} ORDER BY id ASC')
        return [_clean_document(row['data'], self.datetime_fields) for row in rows]

    async def count(self, filters: dict[str, Any]) -> int:
        prepared = self._build_filters(filters)
        return int(await db.fetchval(f'SELECT count(*) FROM {self.table} WHERE data @> $1::jsonb', prepared))

    async def delete_limited(self, limit: int, filters: dict[str, Any]) -> list[dict[str, Any]]:
        prepared = self._build_filters(filters)
        rows = await db.fetch(f'SELECT data FROM {self.table} WHERE data @> $1::jsonb ORDER BY id DESC', prepared)
        documents = [_clean_document(row['data'], self.datetime_fields) for row in rows]
        if len(documents) <= limit:
            return []
        overflow = documents[limit:]
        await db.execute(
            f'DELETE FROM {self.table} WHERE id = ANY($1::bigint[])', [int(d['id']) for d in overflow]
        )
        for document in overflow:
            await self._trigger_delete_hook(document)
        return overflow

    async def adjust_field(self, *, filters: dict[str, Any], field: str, delta: int | float) -> dict[str, Any] | None:
        prepared = self._build_filters(filters)
        current = await self.get(prepared)
        if not current:
            return None
        existing_value = current.get(field, 0) or 0
        if isinstance(existing_value, bool):
            existing_value = int(existing_value)
        return await self.update({'id': current['id'], field: existing_value + delta})

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _short(name: str) -> str:
        if len(name) <= 60:
            return name
        return name[:50] + hashlib.md5(name.encode()).hexdigest()[:8]

    async def _create_index(self, statement: str) -> None:
        try:
            await db.execute(statement)
        except Exception as error:
            logger.warning(f'Failed to create index on {self.name}: {error}')

    async def _find_existing_unique(self, payload: dict[str, Any]) -> dict[str, Any] | None:
        for unique_fields in self.unique_sets:
            if not unique_fields or any(payload.get(f) is None for f in unique_fields):
                continue
            existing = await self.get({f: payload.get(f) for f in unique_fields})
            if existing:
                return existing
        return None

    async def _next_sequence(self, key: str, scope: dict[str, Any]) -> int:
        scope_key = '|'.join(f'{f}={scope.get(f)}' for f in sorted(scope)) if scope else 'global'
        value = await db.fetchval(
            'INSERT INTO "__counters__" (name, scope, value) VALUES ($1, $2, 1) '
            'ON CONFLICT (name, scope) DO UPDATE SET value = "__counters__".value + 1 RETURNING value',
            key,
            scope_key,
        )
        return int(value)

    async def _trigger_update_hook(self, document: dict[str, Any] | None) -> None:
        if not document or not self.update_cache:
            return
        cache_name, arg_names = self.update_cache
        kwargs = {arg_name: document.get(arg_name) for arg_name in arg_names}
        kwargs['data'] = document
        await self._call_cache(cache_name, 'update', kwargs)

    async def _trigger_delete_hook(self, document: dict[str, Any] | None) -> None:
        if not document or not self.delete_cache:
            return
        cache_name, arg_names = self.delete_cache
        kwargs = {arg_name: document.get(arg_name) for arg_name in arg_names}
        await self._call_cache(cache_name, 'delete', kwargs)

    async def _call_cache(self, cache_name: str, method_name: str, kwargs: dict[str, Any]) -> None:
        try:
            from rezon.workflows import cache as cache_module

            cache_handler = getattr(cache_module, cache_name, None)
            if cache_handler is None:
                return
            method = getattr(cache_handler, method_name, None)
            if method is None:
                return
            await method(**kwargs)
        except Exception as error:
            logger.warning(f'Cache sync skipped for {self.name}: {error}')

    def _filter_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {key: value for key, value in payload.items() if value is not None}

    def _build_filters(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {key: self._coerce_value(key, value) for key, value in self._filter_payload(payload).items()}

    def _coerce_value(self, key: str, value: Any) -> Any:
        if value == '':
            return None
        if value is None:
            return None
        if key in self.json_fields:
            return self._coerce_json(value)
        if key in self.datetime_fields:
            return self._coerce_datetime(value)
        default_value = self.defaults.get(key)
        if isinstance(default_value, bool) and isinstance(value, str):
            lowered = value.lower()
            if lowered in {'true', 'false'}:
                return lowered == 'true'
        if isinstance(default_value, int) and isinstance(value, str) and value.isdigit():
            return int(value)
        if isinstance(default_value, float) and isinstance(value, str):
            try:
                return float(value)
            except ValueError:
                return value
        return value

    def _coerce_json(self, value: Any) -> Any:
        if isinstance(value, (list, dict)):
            return deepcopy(value)
        if isinstance(value, str):
            text = value.strip()
            if not text:
                return []
            for parser in (json.loads, ast.literal_eval):
                try:
                    return parser(text)
                except Exception:
                    continue
        return value

    def _coerce_datetime(self, value: Any) -> Any:
        parsed = _parse_dt(value)
        if isinstance(value, str) and not value.strip():
            return None
        return parsed
