from __future__ import annotations

import bz2
import csv
import gzip
import math
import os
import sqlite3
import tempfile
import time
import urllib.request
from collections import defaultdict, deque
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

from .app_paths import user_data_dir

MANUFACTURING_ACTIVITY_ID = 1
REACTION_ACTIVITY_ID = 11
SUPPORTED_ACTIVITY_IDS = (MANUFACTURING_ACTIVITY_ID, REACTION_ACTIVITY_ID)
TECH_II_META_GROUP_ID = 2

SDE_BASE_URL = "https://www.fuzzwork.co.uk/dump/latest"
# Fuzzwork moved individual CSV tables into /dump/latest/csv/ in August 2026
# and currently exposes them as plain .csv files. Keep legacy candidates as a
# fallback so PEARL survives either directory layout without a code update.
SDE_TABLES: dict[str, str] = {
    "invTypes": "invTypes.csv",
    "invGroups": "invGroups.csv",
    "invCategories": "invCategories.csv",
    "invMarketGroups": "invMarketGroups.csv",
    "invMetaTypes": "invMetaTypes.csv",
    "industryActivityProducts": "industryActivityProducts.csv",
    "industryActivityMaterials": "industryActivityMaterials.csv",
    "industryActivity": "industryActivity.csv",
    "invTypeMaterials": "invTypeMaterials.csv",
}
from .runtime_profile import user_agent

SDE_USER_AGENT = user_agent("Industrial Works SDE cache")


class IndustryDataError(RuntimeError):
    pass


@dataclass(frozen=True)
class IndustryProduct:
    type_id: int
    name: str
    market_group_id: int | None
    market_path: str
    group_name: str
    category_name: str
    meta_group_id: int | None


@dataclass(frozen=True)
class IndustryRecipe:
    product_type_id: int
    blueprint_type_id: int
    activity_id: int
    output_quantity: int


@dataclass(frozen=True)
class ReprocessingSource:
    type_id: int
    name: str
    group_name: str
    category_name: str
    market_path: str
    portion_size: int
    volume: float
    outputs: tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class ProductionPlanRow:
    type_id: int
    name: str
    depth: int
    parents: tuple[str, ...]
    process_code: str
    required_quantity: int
    runs: int | None
    output_per_run: int | None
    produced_quantity: int
    surplus_quantity: int
    material_efficiency: int | None
    time_efficiency: int | None
    base_time_seconds: int | None
    effective_time_seconds: int | None
    available_quantity: int
    build_quantity: int
    blueprint_type_id: int | None
    activity_id: int | None


@dataclass(frozen=True)
class ProductionPlanEdge:
    parent_type_id: int
    material_type_id: int
    quantity: int


@dataclass(frozen=True)
class ProductionPlan:
    root_type_id: int
    target_quantity: int
    rows: tuple[ProductionPlanRow, ...]
    edges: tuple[ProductionPlanEdge, ...] = ()


def industry_cache_dir() -> Path:
    path = user_data_dir() / "industry_sde"
    path.mkdir(parents=True, exist_ok=True)
    return path


def industry_database_path() -> Path:
    return industry_cache_dir() / "industry.sqlite"


def _as_int(value: object, default: int = 0) -> int:
    try:
        if value in (None, ""):
            return default
        return int(float(str(value)))
    except (TypeError, ValueError):
        return default


def _as_optional_int(value: object) -> int | None:
    if value in (None, ""):
        return None
    result = _as_int(value, -1)
    return result if result >= 0 else None


def _as_bool(value: object, default: bool = False) -> bool:
    text = str(value or "").strip().casefold()
    if text in {"1", "true", "yes"}:
        return True
    if text in {"0", "false", "no"}:
        return False
    return default


def _pick(row: dict[str, str], *keys: str, default: str = "") -> str:
    for key in keys:
        if key in row and row[key] not in (None, ""):
            return str(row[key])
    return default


def _open_csv_text(path: Path):
    suffixes = [part.casefold() for part in path.suffixes]
    if suffixes and suffixes[-1] == ".bz2":
        return bz2.open(path, "rt", encoding="utf-8-sig", newline="")
    if suffixes and suffixes[-1] == ".gz":
        return gzip.open(path, "rt", encoding="utf-8-sig", newline="")
    return path.open("rt", encoding="utf-8-sig", newline="")


def _iter_csv(path: Path) -> Iterable[dict[str, str]]:
    with _open_csv_text(path) as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise IndustryDataError(f"CSV sem cabeçalho: {path.name}")
        yield from reader


def _validate_downloaded_table(path: Path) -> None:
    if not path.exists() or path.stat().st_size < 32:
        raise IndustryDataError(f"Download inválido ou vazio: {path.name}")
    try:
        with _open_csv_text(path) as probe:
            header = probe.readline().strip()
    except (OSError, UnicodeError) as exc:
        raise IndustryDataError(f"Arquivo SDE inválido: {path.name}") from exc
    if not header or "," not in header:
        raise IndustryDataError(f"CSV SDE sem cabeçalho válido: {path.name}")


def _download_file(url: str, destination: Path, timeout: float = 45.0) -> None:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": SDE_USER_AGENT, "Accept-Encoding": "identity"},
    )
    with urllib.request.urlopen(request, timeout=max(5.0, float(timeout))) as response:
        with destination.open("wb") as output:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
            output.flush()
            os.fsync(output.fileno())
    _validate_downloaded_table(destination)


def _download_table(table: str, filename: str, temp_dir: Path, timeout: float) -> Path:
    # Current Fuzzwork layout first, then legacy compressed layouts.
    stem = filename[:-4] if filename.casefold().endswith(".csv") else filename
    candidates = [
        (f"{SDE_BASE_URL}/csv/{stem}.csv", temp_dir / f"{stem}.csv"),
        (f"{SDE_BASE_URL}/{stem}.csv.bz2", temp_dir / f"{stem}.csv.bz2"),
        (f"{SDE_BASE_URL}/{stem}.csv.gz", temp_dir / f"{stem}.csv.gz"),
        (f"{SDE_BASE_URL}/{stem}.csv", temp_dir / f"{stem}.csv"),
    ]
    errors: list[str] = []
    for url, target in candidates:
        try:
            target.unlink(missing_ok=True)
            _download_file(url, target, timeout=timeout)
            return target
        except Exception as exc:
            target.unlink(missing_ok=True)
            errors.append(f"{url}: {exc}")
    raise IndustryDataError(
        f"Não foi possível baixar {table}. Fontes tentadas: " + " | ".join(errors)
    )


def _insert_many(connection: sqlite3.Connection, sql: str, rows: Iterable[tuple[object, ...]], batch: int = 5000) -> None:
    pending: list[tuple[object, ...]] = []
    for row in rows:
        pending.append(row)
        if len(pending) >= batch:
            connection.executemany(sql, pending)
            pending.clear()
    if pending:
        connection.executemany(sql, pending)


def build_industry_database_from_files(
    files: dict[str, Path],
    destination: Path,
    *,
    downloaded_at: float | None = None,
) -> Path:
    missing = [key for key in SDE_TABLES if key not in files or not Path(files[key]).exists()]
    if missing:
        raise IndustryDataError("Tabelas SDE ausentes: " + ", ".join(missing))

    destination.parent.mkdir(parents=True, exist_ok=True)
    temp_db = destination.with_suffix(".tmp.sqlite")
    try:
        temp_db.unlink(missing_ok=True)
    except OSError:
        pass

    connection = sqlite3.connect(temp_db)
    try:
        connection.executescript(
            """
            PRAGMA journal_mode=OFF;
            PRAGMA synchronous=OFF;
            PRAGMA temp_store=MEMORY;
            CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE types (
                type_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                group_id INTEGER,
                market_group_id INTEGER,
                published INTEGER NOT NULL DEFAULT 0,
                meta_group_id INTEGER,
                portion_size INTEGER NOT NULL DEFAULT 1,
                volume REAL NOT NULL DEFAULT 0
            );
            CREATE TABLE groups (
                group_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category_id INTEGER,
                published INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE categories (
                category_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                published INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE market_groups (
                market_group_id INTEGER PRIMARY KEY,
                parent_id INTEGER,
                name TEXT NOT NULL
            );
            CREATE TABLE recipes (
                product_type_id INTEGER NOT NULL,
                blueprint_type_id INTEGER NOT NULL,
                activity_id INTEGER NOT NULL,
                output_quantity INTEGER NOT NULL,
                PRIMARY KEY (product_type_id, blueprint_type_id, activity_id)
            );
            CREATE TABLE materials (
                blueprint_type_id INTEGER NOT NULL,
                activity_id INTEGER NOT NULL,
                material_type_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                PRIMARY KEY (blueprint_type_id, activity_id, material_type_id)
            );
            CREATE TABLE activity_times (
                blueprint_type_id INTEGER NOT NULL,
                activity_id INTEGER NOT NULL,
                time_seconds INTEGER NOT NULL,
                PRIMARY KEY (blueprint_type_id, activity_id)
            );
            CREATE TABLE reprocessing_outputs (
                source_type_id INTEGER NOT NULL,
                material_type_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                PRIMARY KEY (source_type_id, material_type_id)
            );
            """
        )

        def type_rows() -> Iterable[tuple[object, ...]]:
            for row in _iter_csv(Path(files["invTypes"])):
                type_id = _as_int(_pick(row, "typeID", "typeId"), 0)
                name = _pick(row, "typeName", "name").strip()
                if type_id <= 0 or not name:
                    continue
                yield (
                    type_id,
                    name,
                    _as_optional_int(_pick(row, "groupID", "groupId")),
                    _as_optional_int(_pick(row, "marketGroupID", "marketGroupId")),
                    1 if _as_bool(_pick(row, "published"), False) else 0,
                    None,
                    max(1, _as_int(_pick(row, "portionSize", "portion_size"), 1)),
                    max(0.0, float(_pick(row, "volume", default="0") or 0.0)),
                )

        _insert_many(
            connection,
            "INSERT OR REPLACE INTO types(type_id,name,group_id,market_group_id,published,meta_group_id,portion_size,volume) VALUES (?,?,?,?,?,?,?,?)",
            type_rows(),
        )

        def group_rows() -> Iterable[tuple[object, ...]]:
            for row in _iter_csv(Path(files["invGroups"])):
                group_id = _as_int(_pick(row, "groupID", "groupId"), 0)
                name = _pick(row, "groupName", "name").strip()
                if group_id <= 0 or not name:
                    continue
                yield (
                    group_id,
                    name,
                    _as_optional_int(_pick(row, "categoryID", "categoryId")),
                    1 if _as_bool(_pick(row, "published"), True) else 0,
                )

        _insert_many(
            connection,
            "INSERT OR REPLACE INTO groups(group_id,name,category_id,published) VALUES (?,?,?,?)",
            group_rows(),
        )

        def category_rows() -> Iterable[tuple[object, ...]]:
            for row in _iter_csv(Path(files["invCategories"])):
                category_id = _as_int(_pick(row, "categoryID", "categoryId"), 0)
                name = _pick(row, "categoryName", "name").strip()
                if category_id <= 0 or not name:
                    continue
                yield (
                    category_id,
                    name,
                    1 if _as_bool(_pick(row, "published"), True) else 0,
                )

        _insert_many(
            connection,
            "INSERT OR REPLACE INTO categories(category_id,name,published) VALUES (?,?,?)",
            category_rows(),
        )

        def market_group_rows() -> Iterable[tuple[object, ...]]:
            for row in _iter_csv(Path(files["invMarketGroups"])):
                market_group_id = _as_int(_pick(row, "marketGroupID", "marketGroupId"), 0)
                name = _pick(row, "marketGroupName", "name").strip()
                if market_group_id <= 0 or not name:
                    continue
                yield (
                    market_group_id,
                    _as_optional_int(_pick(row, "parentGroupID", "parentMarketGroupID", "parentGroupId")),
                    name,
                )

        _insert_many(
            connection,
            "INSERT OR REPLACE INTO market_groups(market_group_id,parent_id,name) VALUES (?,?,?)",
            market_group_rows(),
        )

        def meta_rows() -> Iterable[tuple[object, ...]]:
            for row in _iter_csv(Path(files["invMetaTypes"])):
                type_id = _as_int(_pick(row, "typeID", "typeId"), 0)
                meta_group_id = _as_optional_int(_pick(row, "metaGroupID", "metaGroupId"))
                if type_id <= 0 or meta_group_id is None:
                    continue
                yield (meta_group_id, type_id)

        _insert_many(
            connection,
            "UPDATE types SET meta_group_id=? WHERE type_id=?",
            meta_rows(),
        )

        def recipe_rows() -> Iterable[tuple[object, ...]]:
            for row in _iter_csv(Path(files["industryActivityProducts"])):
                activity_id = _as_int(_pick(row, "activityID", "activityId"), 0)
                if activity_id not in SUPPORTED_ACTIVITY_IDS:
                    continue
                blueprint_type_id = _as_int(_pick(row, "typeID", "blueprintTypeID"), 0)
                product_type_id = _as_int(_pick(row, "productTypeID", "productTypeId"), 0)
                quantity = max(1, _as_int(_pick(row, "quantity"), 1))
                if blueprint_type_id <= 0 or product_type_id <= 0:
                    continue
                yield (product_type_id, blueprint_type_id, activity_id, quantity)

        _insert_many(
            connection,
            "INSERT OR REPLACE INTO recipes(product_type_id,blueprint_type_id,activity_id,output_quantity) VALUES (?,?,?,?)",
            recipe_rows(),
        )

        def material_rows() -> Iterable[tuple[object, ...]]:
            for row in _iter_csv(Path(files["industryActivityMaterials"])):
                activity_id = _as_int(_pick(row, "activityID", "activityId"), 0)
                if activity_id not in SUPPORTED_ACTIVITY_IDS:
                    continue
                blueprint_type_id = _as_int(_pick(row, "typeID", "blueprintTypeID"), 0)
                material_type_id = _as_int(_pick(row, "materialTypeID", "materialTypeId"), 0)
                quantity = max(1, _as_int(_pick(row, "quantity"), 1))
                if blueprint_type_id <= 0 or material_type_id <= 0:
                    continue
                yield (blueprint_type_id, activity_id, material_type_id, quantity)

        _insert_many(
            connection,
            "INSERT OR REPLACE INTO materials(blueprint_type_id,activity_id,material_type_id,quantity) VALUES (?,?,?,?)",
            material_rows(),
        )

        def activity_time_rows() -> Iterable[tuple[object, ...]]:
            for row in _iter_csv(Path(files["industryActivity"])):
                activity_id = _as_int(_pick(row, "activityID", "activityId"), 0)
                if activity_id not in SUPPORTED_ACTIVITY_IDS:
                    continue
                blueprint_type_id = _as_int(_pick(row, "typeID", "blueprintTypeID"), 0)
                time_seconds = max(1, _as_int(_pick(row, "time"), 1))
                if blueprint_type_id <= 0:
                    continue
                yield (blueprint_type_id, activity_id, time_seconds)

        _insert_many(
            connection,
            "INSERT OR REPLACE INTO activity_times(blueprint_type_id,activity_id,time_seconds) VALUES (?,?,?)",
            activity_time_rows(),
        )

        def reprocessing_rows() -> Iterable[tuple[object, ...]]:
            for row in _iter_csv(Path(files["invTypeMaterials"])):
                source_type_id = _as_int(_pick(row, "typeID", "typeId"), 0)
                material_type_id = _as_int(_pick(row, "materialTypeID", "materialTypeId"), 0)
                quantity = max(0, _as_int(_pick(row, "quantity"), 0))
                if source_type_id <= 0 or material_type_id <= 0 or quantity <= 0:
                    continue
                yield (source_type_id, material_type_id, quantity)

        _insert_many(
            connection,
            "INSERT OR REPLACE INTO reprocessing_outputs(source_type_id,material_type_id,quantity) VALUES (?,?,?)",
            reprocessing_rows(),
        )

        connection.executescript(
            """
            CREATE INDEX idx_types_name ON types(name COLLATE NOCASE);
            CREATE INDEX idx_types_market_group ON types(market_group_id);
            CREATE INDEX idx_recipes_product ON recipes(product_type_id, activity_id);
            CREATE INDEX idx_materials_recipe ON materials(blueprint_type_id, activity_id);
            CREATE INDEX idx_materials_type ON materials(material_type_id);
            CREATE INDEX idx_activity_times_recipe ON activity_times(blueprint_type_id, activity_id);
            CREATE INDEX idx_reprocessing_material ON reprocessing_outputs(material_type_id, source_type_id);
            """
        )
        timestamp = float(downloaded_at if downloaded_at is not None else time.time())
        connection.executemany(
            "INSERT OR REPLACE INTO metadata(key,value) VALUES (?,?)",
            [
                ("source", SDE_BASE_URL),
                ("downloaded_at", f"{timestamp:.6f}"),
                ("schema", "pearl-industry-sde-v3"),
            ],
        )
        connection.commit()
        quick = connection.execute("PRAGMA quick_check").fetchone()
        if not quick or str(quick[0]).casefold() != "ok":
            raise IndustryDataError("Falha na verificação do cache industrial")
    finally:
        connection.close()

    os.replace(temp_db, destination)
    return destination


def refresh_industry_database(
    destination: Path | None = None,
    *,
    progress: Callable[[str], None] | None = None,
    timeout: float = 45.0,
) -> Path:
    destination = Path(destination or industry_database_path())
    cache_dir = destination.parent
    cache_dir.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="industry-download-", dir=cache_dir))
    downloaded: dict[str, Path] = {}
    try:
        total = len(SDE_TABLES)
        for index, (table, filename) in enumerate(SDE_TABLES.items(), start=1):
            if progress is not None:
                progress(f"download:{index}:{total}:{table}")
            downloaded[table] = _download_table(table, filename, temp_dir, timeout)
        if progress is not None:
            progress("build")
        return build_industry_database_from_files(downloaded, destination)
    finally:
        for path in temp_dir.glob("*"):
            try:
                path.unlink()
            except OSError:
                pass
        try:
            temp_dir.rmdir()
        except OSError:
            pass


def _combined_reduction_multiplier(reductions: Iterable[float]) -> float:
    value = 1.0
    for reduction in reductions:
        try:
            pct = max(0.0, min(99.0, float(reduction)))
        except (TypeError, ValueError):
            pct = 0.0
        value *= 1.0 - pct / 100.0
    return max(0.0, value)


def material_quantity_for_runs(
    base_quantity: int,
    runs: int,
    material_efficiency: int,
    extra_reductions: Iterable[float] = (),
) -> int:
    base_quantity = max(1, int(base_quantity))
    runs = max(0, int(runs))
    if runs <= 0:
        return 0
    me = min(10, max(0, int(material_efficiency)))
    base_after_me = (base_quantity * runs * (100 - me)) / 100.0
    adjusted = int(math.ceil(base_after_me * _combined_reduction_multiplier(extra_reductions) - 1e-12))
    # EVE never allows a material line to fall below one unit per run.
    return max(runs, adjusted)


def production_time_for_runs(
    base_time_seconds: int,
    runs: int,
    time_efficiency: int,
    reductions: Iterable[float] = (),
) -> int:
    base_time_seconds = max(1, int(base_time_seconds))
    runs = max(0, int(runs))
    if runs <= 0:
        return 0
    te = min(20, max(0, int(time_efficiency)))
    value = base_time_seconds * runs * (1.0 - te / 100.0)
    value *= _combined_reduction_multiplier(reductions)
    return max(1, int(math.ceil(value - 1e-12)))


class IndustryDatabase:
    def __init__(self, path: Path | None = None) -> None:
        self.path = Path(path or industry_database_path())
        self._market_group_cache: dict[int, tuple[int | None, str]] | None = None
        self._market_path_cache: dict[int, str] = {}

    def is_ready(self) -> bool:
        if not self.path.exists() or self.path.stat().st_size <= 0:
            return False
        try:
            with self._connect() as connection:
                row = connection.execute(
                    "SELECT value FROM metadata WHERE key='schema'"
                ).fetchone()
                return bool(row and row[0] == "pearl-industry-sde-v3")
        except sqlite3.Error:
            return False

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def downloaded_at(self) -> float:
        if not self.is_ready():
            return 0.0
        try:
            with self._connect() as connection:
                row = connection.execute(
                    "SELECT value FROM metadata WHERE key='downloaded_at'"
                ).fetchone()
                return float(row[0]) if row else 0.0
        except (sqlite3.Error, TypeError, ValueError):
            return 0.0

    def _load_market_groups(self) -> dict[int, tuple[int | None, str]]:
        if self._market_group_cache is not None:
            return self._market_group_cache
        values: dict[int, tuple[int | None, str]] = {}
        with self._connect() as connection:
            for row in connection.execute(
                "SELECT market_group_id,parent_id,name FROM market_groups"
            ):
                values[int(row[0])] = (
                    int(row[1]) if row[1] is not None else None,
                    str(row[2]),
                )
        self._market_group_cache = values
        return values

    def market_group_path(self, market_group_id: int | None) -> str:
        if market_group_id is None:
            return ""
        group_id = int(market_group_id)
        cached = self._market_path_cache.get(group_id)
        if cached is not None:
            return cached
        groups = self._load_market_groups()
        names: list[str] = []
        current: int | None = group_id
        seen: set[int] = set()
        while current is not None and current not in seen:
            seen.add(current)
            value = groups.get(current)
            if value is None:
                break
            parent, name = value
            names.append(name)
            current = parent
        path = " > ".join(reversed(names))
        self._market_path_cache[group_id] = path
        return path

    def market_groups_with_products(self) -> list[tuple[int, str, int]]:
        if not self.is_ready():
            return []
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT t.market_group_id, COUNT(DISTINCT t.type_id) AS item_count
                FROM types t
                JOIN recipes r ON r.product_type_id=t.type_id
                WHERE t.published=1 AND t.market_group_id IS NOT NULL
                  AND r.activity_id IN (?,?)
                GROUP BY t.market_group_id
                """,
                SUPPORTED_ACTIVITY_IDS,
            ).fetchall()
        values = [
            (int(row[0]), self.market_group_path(int(row[0])), int(row[1]))
            for row in rows
        ]
        return sorted((value for value in values if value[1]), key=lambda value: value[1].casefold())

    def products_for_market_group(self, market_group_id: int) -> list[IndustryProduct]:
        if not self.is_ready():
            return []
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT DISTINCT t.type_id,t.name,t.market_group_id,g.name,c.name,t.meta_group_id
                FROM types t
                JOIN recipes r ON r.product_type_id=t.type_id
                LEFT JOIN groups g ON g.group_id=t.group_id
                LEFT JOIN categories c ON c.category_id=g.category_id
                WHERE t.published=1 AND t.market_group_id=?
                  AND r.activity_id IN (?,?)
                ORDER BY t.name COLLATE NOCASE
                """,
                (int(market_group_id), *SUPPORTED_ACTIVITY_IDS),
            ).fetchall()
        return [self._product_from_row(row) for row in rows]

    def search_products(self, text: str, limit: int = 80) -> list[IndustryProduct]:
        query = str(text or "").strip()
        if not self.is_ready() or not query:
            return []
        pattern = f"%{query}%"
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT DISTINCT t.type_id,t.name,t.market_group_id,g.name,c.name,t.meta_group_id
                FROM types t
                JOIN recipes r ON r.product_type_id=t.type_id
                LEFT JOIN groups g ON g.group_id=t.group_id
                LEFT JOIN categories c ON c.category_id=g.category_id
                WHERE t.published=1 AND t.name LIKE ? COLLATE NOCASE
                  AND r.activity_id IN (?,?)
                ORDER BY CASE WHEN t.name LIKE ? COLLATE NOCASE THEN 0 ELSE 1 END,
                         t.name COLLATE NOCASE
                LIMIT ?
                """,
                (pattern, *SUPPORTED_ACTIVITY_IDS, f"{query}%", max(1, int(limit))),
            ).fetchall()
        return [self._product_from_row(row) for row in rows]

    def product(self, type_id: int) -> IndustryProduct | None:
        if not self.is_ready():
            return None
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT t.type_id,t.name,t.market_group_id,g.name,c.name,t.meta_group_id
                FROM types t
                LEFT JOIN groups g ON g.group_id=t.group_id
                LEFT JOIN categories c ON c.category_id=g.category_id
                WHERE t.type_id=?
                """,
                (int(type_id),),
            ).fetchone()
        return self._product_from_row(row) if row is not None else None

    def type_volume(self, type_id: int) -> float:
        if not self.is_ready():
            return 0.0
        with self._connect() as connection:
            row = connection.execute(
                "SELECT volume FROM types WHERE type_id=?",
                (int(type_id),),
            ).fetchone()
        try:
            return max(0.0, float(row[0] if row is not None else 0.0))
        except (TypeError, ValueError):
            return 0.0

    def _product_from_row(self, row: sqlite3.Row) -> IndustryProduct:
        market_group_id = int(row[2]) if row[2] is not None else None
        return IndustryProduct(
            type_id=int(row[0]),
            name=str(row[1]),
            market_group_id=market_group_id,
            market_path=self.market_group_path(market_group_id),
            group_name=str(row[3] or ""),
            category_name=str(row[4] or ""),
            meta_group_id=int(row[5]) if row[5] is not None else None,
        )

    def recipe_for_product(self, product_type_id: int) -> IndustryRecipe | None:
        if not self.is_ready():
            return None
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT product_type_id,blueprint_type_id,activity_id,output_quantity
                FROM recipes
                WHERE product_type_id=? AND activity_id IN (?,?)
                ORDER BY CASE activity_id WHEN ? THEN 0 ELSE 1 END, blueprint_type_id
                LIMIT 1
                """,
                (
                    int(product_type_id),
                    *SUPPORTED_ACTIVITY_IDS,
                    MANUFACTURING_ACTIVITY_ID,
                ),
            ).fetchone()
        if row is None:
            return None
        return IndustryRecipe(
            product_type_id=int(row[0]),
            blueprint_type_id=int(row[1]),
            activity_id=int(row[2]),
            output_quantity=max(1, int(row[3])),
        )

    def materials_for_recipe(self, recipe: IndustryRecipe) -> list[tuple[int, int]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT material_type_id,quantity
                FROM materials
                WHERE blueprint_type_id=? AND activity_id=?
                ORDER BY material_type_id
                """,
                (recipe.blueprint_type_id, recipe.activity_id),
            ).fetchall()
        return [(int(row[0]), max(1, int(row[1]))) for row in rows]

    def default_me_for_product(self, product_type_id: int, activity_id: int, normal_default: int = 10) -> int:
        if int(activity_id) == REACTION_ACTIVITY_ID:
            return 0
        product = self.product(product_type_id)
        if product is not None and product.meta_group_id == TECH_II_META_GROUP_ID:
            return 2
        return min(10, max(0, int(normal_default)))

    def default_te_for_product(self, product_type_id: int, activity_id: int, normal_default: int = 20) -> int:
        if int(activity_id) == REACTION_ACTIVITY_ID:
            return 0
        product = self.product(product_type_id)
        if product is not None and product.meta_group_id == TECH_II_META_GROUP_ID:
            return 4
        return min(20, max(0, int(normal_default)))

    def activity_time_for_recipe(self, recipe: IndustryRecipe) -> int:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT time_seconds FROM activity_times WHERE blueprint_type_id=? AND activity_id=?",
                (int(recipe.blueprint_type_id), int(recipe.activity_id)),
            ).fetchone()
        return max(1, int(row[0])) if row is not None else 1

    def type_id_by_name(self, name: str) -> int | None:
        if not self.is_ready():
            return None
        with self._connect() as connection:
            row = connection.execute(
                "SELECT type_id FROM types WHERE name=? COLLATE NOCASE LIMIT 1",
                (str(name).strip(),),
            ).fetchone()
        return int(row[0]) if row is not None else None

    def mining_products(self) -> list[IndustryProduct]:
        """Return every published SDE item in the Asteroid category.

        This lightweight catalog is used by Mining storage selection to detect
        which asset locations already contain asteroid/moon/ice variants,
        including compressed grades, without issuing one SQLite query per asset.
        """
        if not self.is_ready():
            return []
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT t.type_id,t.name,t.market_group_id,g.name,c.name,t.meta_group_id
                FROM types t
                LEFT JOIN groups g ON g.group_id=t.group_id
                LEFT JOIN categories c ON c.category_id=g.category_id
                WHERE t.published=1 AND LOWER(COALESCE(c.name,''))='asteroid'
                ORDER BY t.name COLLATE NOCASE
                """
            ).fetchall()
        return [self._product_from_row(row) for row in rows]

    def reprocessing_sources_for_materials(self, material_type_ids: Iterable[int]) -> list[ReprocessingSource]:
        ids = sorted({int(value) for value in material_type_ids if int(value) > 0})
        if not ids or not self.is_ready():
            return []
        placeholders = ",".join("?" for _ in ids)
        with self._connect() as connection:
            source_rows = connection.execute(
                f"""
                SELECT DISTINCT t.type_id,t.name,t.group_id,t.market_group_id,t.portion_size,t.volume,
                       COALESCE(g.name,''),COALESCE(c.name,'')
                FROM reprocessing_outputs ro
                JOIN types t ON t.type_id=ro.source_type_id
                LEFT JOIN groups g ON g.group_id=t.group_id
                LEFT JOIN categories c ON c.category_id=g.category_id
                WHERE ro.material_type_id IN ({placeholders}) AND t.published=1
                  AND LOWER(COALESCE(c.name,''))='asteroid'
                """,
                ids,
            ).fetchall()
            results: list[ReprocessingSource] = []
            for row in source_rows:
                source_id = int(row[0])
                outputs = connection.execute(
                    f"SELECT material_type_id,quantity FROM reprocessing_outputs WHERE source_type_id=? AND material_type_id IN ({placeholders}) ORDER BY material_type_id",
                    (source_id, *ids),
                ).fetchall()
                results.append(ReprocessingSource(
                    type_id=source_id,
                    name=str(row[1]),
                    group_name=str(row[6] or ""),
                    category_name=str(row[7] or ""),
                    market_path=self.market_group_path(int(row[3]) if row[3] is not None else None),
                    portion_size=max(1, int(row[4] or 1)),
                    volume=max(0.0, float(row[5] or 0.0)),
                    outputs=tuple((int(item[0]), int(item[1])) for item in outputs),
                ))
        return results

    def leaf_process_code(self, product: IndustryProduct | None) -> str:
        if product is None:
            return "base"
        text = " ".join(
            (product.market_path, product.group_name, product.category_name)
        ).casefold()
        if "planetary material" in text or "planetary commodit" in text or ("planetary" in text and "commodit" in text):
            return "pi"
        if "moon material" in text or "raw moon" in text:
            return "moon"
        if "mineral" in text:
            return "mineral"
        if "salvage" in text or "ancient" in text or "sleeper" in text:
            return "exploration"
        if "gas" in text:
            return "gas"
        if "ice" in text:
            return "ice"
        return "base"

    def build_plan(
        self,
        root_type_id: int,
        target_quantity: int,
        *,
        me_overrides: dict[int, int] | None = None,
        te_overrides: dict[int, int] | None = None,
        default_me: int = 10,
        default_te: int = 20,
        available_quantities: dict[int, int] | None = None,
        acquired_type_ids: set[int] | None = None,
        manufacturing_material_reductions: Iterable[float] = (),
        manufacturing_time_reductions: Iterable[float] = (),
        reaction_material_reductions: Iterable[float] = (),
        reaction_time_reductions: Iterable[float] = (),
        manufacturing_material_reductions_for_product: Callable[[IndustryProduct | None], Iterable[float]] | None = None,
        manufacturing_time_reductions_for_product: Callable[[IndustryProduct | None], Iterable[float]] | None = None,
        reaction_material_reductions_for_product: Callable[[IndustryProduct | None], Iterable[float]] | None = None,
        reaction_time_reductions_for_product: Callable[[IndustryProduct | None], Iterable[float]] | None = None,
        available_quantity_resolver: Callable[[int, IndustryRecipe | None, tuple[int, ...]], int] | None = None,
        blueprint_efficiency_resolver: Callable[[int, IndustryRecipe, int], tuple[int, int] | None] | None = None,
        progress: Callable[[int, int], None] | None = None,
    ) -> ProductionPlan:
        if not self.is_ready():
            raise IndustryDataError("Dados industriais ainda não foram baixados")
        root_type_id = int(root_type_id)
        target_quantity = max(1, int(target_quantity))
        me_values_override = {
            int(key): min(10, max(0, int(value)))
            for key, value in (me_overrides or {}).items()
        }
        te_values_override = {
            int(key): min(20, max(0, int(value)))
            for key, value in (te_overrides or {}).items()
        }
        available = {int(key): max(0, int(value)) for key, value in (available_quantities or {}).items()}
        acquired = {int(value) for value in (acquired_type_ids or set())}
        manufacturing_material_reductions = tuple(float(value) for value in manufacturing_material_reductions)
        manufacturing_time_reductions = tuple(float(value) for value in manufacturing_time_reductions)
        reaction_material_reductions = tuple(float(value) for value in reaction_material_reductions)
        reaction_time_reductions = tuple(float(value) for value in reaction_time_reductions)

        demands: defaultdict[int, int] = defaultdict(int)
        demands[root_type_id] = target_quantity
        runs: defaultdict[int, int] = defaultdict(int)
        depths: defaultdict[int, int] = defaultdict(int)
        parents: defaultdict[int, set[int]] = defaultdict(set)
        queue: deque[int] = deque([root_type_id])
        recipes: dict[int, IndustryRecipe | None] = {}
        products: dict[int, IndustryProduct | None] = {}
        me_values: dict[int, int] = {}
        te_values: dict[int, int] = {}
        material_totals: dict[tuple[int, int], int] = {}
        update_count = 0

        def recipe_for(type_id: int) -> IndustryRecipe | None:
            if type_id not in recipes:
                recipes[type_id] = self.recipe_for_product(type_id)
            return recipes[type_id]

        def stock_available(type_id: int, recipe: IndustryRecipe | None = None) -> int:
            """Return the real stock visible to this plan, without demand clipping.

            ``available_quantity`` is displayed to the user as Stock/Estoque, so it
            must remain the complete ESI quantity.  The old implementation used
            ``min(demand, stock)`` for both planning and display, which made 64
            owned units appear as 20 whenever the current plan only needed 20.
            """
            quantity = int(available.get(int(type_id), 0))
            if available_quantity_resolver is not None:
                try:
                    quantity = max(0, int(available_quantity_resolver(
                        int(type_id),
                        recipe,
                        tuple(sorted(parents.get(int(type_id), set()))),
                    )))
                except (TypeError, ValueError):
                    quantity = 0
            return max(0, quantity)

        def supplied(type_id: int, demand: int, recipe: IndustryRecipe | None = None) -> int:
            # Manual "acquired" means the plan is intentionally satisfied, but
            # it must not fabricate an ESI stock number in the Stock column.
            if int(type_id) in acquired:
                return max(0, int(demand))
            return min(max(0, int(demand)), stock_available(type_id, recipe))

        while queue:
            update_count += 1
            if progress is not None and (update_count == 1 or update_count % 20 == 0):
                progress(update_count, len(queue))
            if update_count > 200000:
                raise IndustryDataError("Cadeia industrial excedeu o limite seguro de expansão")
            type_id = queue.popleft()
            recipe = recipe_for(type_id)
            if recipe is None:
                continue
            gross_required = int(demands[type_id])
            build_required = max(0, gross_required - supplied(type_id, gross_required, recipe))
            output_per_run = max(1, recipe.output_quantity)
            required_runs = int(math.ceil(float(build_required) / float(output_per_run))) if build_required else 0
            previous_runs = runs[type_id]
            if required_runs <= previous_runs:
                continue
            suggested_efficiency: tuple[int, int] | None = None
            if recipe.activity_id == MANUFACTURING_ACTIVITY_ID and blueprint_efficiency_resolver is not None:
                suggested_efficiency = blueprint_efficiency_resolver(type_id, recipe, required_runs)
            me_default = self.default_me_for_product(type_id, recipe.activity_id, default_me)
            te_default = self.default_te_for_product(type_id, recipe.activity_id, default_te)
            if suggested_efficiency is not None:
                try:
                    me_default = min(10, max(0, int(suggested_efficiency[0])))
                    te_default = min(20, max(0, int(suggested_efficiency[1])))
                except (TypeError, ValueError, IndexError):
                    pass
            me = me_values_override.get(type_id, me_default)
            te = te_values_override.get(type_id, te_default)
            me_values[type_id] = me
            te_values[type_id] = te
            runs[type_id] = required_runs
            current_product = products.get(type_id)
            if type_id not in products:
                current_product = self.product(type_id)
                products[type_id] = current_product
            for material_type_id, base_quantity in self.materials_for_recipe(recipe):
                parents[material_type_id].add(type_id)
                depths[material_type_id] = max(depths[material_type_id], depths[type_id] + 1)
                key = (type_id, material_type_id)
                old_total = material_totals.get(key, 0)
                if recipe.activity_id == REACTION_ACTIVITY_ID:
                    extra = reaction_material_reductions
                    if reaction_material_reductions_for_product is not None:
                        extra = tuple(extra) + tuple(reaction_material_reductions_for_product(current_product))
                    new_total = material_quantity_for_runs(base_quantity, required_runs, 0, extra)
                else:
                    extra = manufacturing_material_reductions
                    if manufacturing_material_reductions_for_product is not None:
                        extra = tuple(extra) + tuple(manufacturing_material_reductions_for_product(current_product))
                    new_total = material_quantity_for_runs(
                        base_quantity, required_runs, me, extra
                    )
                delta = new_total - old_total
                material_totals[key] = new_total
                if delta > 0:
                    demands[material_type_id] += delta
                    queue.append(material_type_id)

        if progress is not None:
            progress(update_count, 0)

        all_type_ids = set(demands)
        for type_id in all_type_ids:
            if type_id not in products:
                products[type_id] = self.product(type_id)

        rows: list[ProductionPlanRow] = []
        for type_id in all_type_ids:
            product = products.get(type_id)
            recipe = recipe_for(type_id)
            required = int(demands[type_id])
            available_quantity = stock_available(type_id, recipe)
            available_used = supplied(type_id, required, recipe)
            build_required = max(0, required - available_used)
            parent_names = tuple(
                sorted(
                    (
                        (products.get(parent_id) or self.product(parent_id)).name
                        if (products.get(parent_id) or self.product(parent_id)) is not None
                        else str(parent_id)
                    )
                    for parent_id in parents.get(type_id, set())
                )
            )
            if recipe is not None:
                planned_runs = int(runs[type_id])
                output_per_run = max(1, int(recipe.output_quantity))
                produced = planned_runs * output_per_run
                process_code = "reaction" if recipe.activity_id == REACTION_ACTIVITY_ID else "manufacturing"
                me_value = 0 if recipe.activity_id == REACTION_ACTIVITY_ID else int(
                    me_values.get(type_id, self.default_me_for_product(type_id, recipe.activity_id, default_me))
                )
                te_value = 0 if recipe.activity_id == REACTION_ACTIVITY_ID else int(
                    te_values.get(type_id, self.default_te_for_product(type_id, recipe.activity_id, default_te))
                )
                base_time = self.activity_time_for_recipe(recipe)
                if recipe.activity_id == REACTION_ACTIVITY_ID:
                    reductions = tuple(reaction_time_reductions)
                    if reaction_time_reductions_for_product is not None:
                        reductions += tuple(reaction_time_reductions_for_product(product))
                else:
                    reductions = tuple(manufacturing_time_reductions)
                    if manufacturing_time_reductions_for_product is not None:
                        reductions += tuple(manufacturing_time_reductions_for_product(product))
                effective_time = production_time_for_runs(base_time, planned_runs, te_value, reductions)
                blueprint_type_id: int | None = recipe.blueprint_type_id
                activity_id: int | None = recipe.activity_id
            else:
                planned_runs = None
                output_per_run = None
                produced = build_required
                process_code = self.leaf_process_code(product)
                me_value = None
                te_value = None
                base_time = None
                effective_time = None
                blueprint_type_id = None
                activity_id = None
            rows.append(
                ProductionPlanRow(
                    type_id=type_id,
                    name=product.name if product is not None else str(type_id),
                    depth=int(depths[type_id]),
                    parents=parent_names,
                    process_code=process_code,
                    required_quantity=required,
                    runs=planned_runs,
                    output_per_run=output_per_run,
                    produced_quantity=produced,
                    surplus_quantity=max(0, produced - build_required),
                    material_efficiency=me_value,
                    time_efficiency=te_value,
                    base_time_seconds=base_time,
                    effective_time_seconds=effective_time,
                    available_quantity=available_quantity,
                    build_quantity=build_required,
                    blueprint_type_id=blueprint_type_id,
                    activity_id=activity_id,
                )
            )

        rows.sort(
            key=lambda row: (
                row.depth,
                0 if row.type_id == root_type_id else 1,
                row.name.casefold(),
            )
        )
        edges = tuple(
            ProductionPlanEdge(
                parent_type_id=int(parent_type_id),
                material_type_id=int(material_type_id),
                quantity=max(0, int(quantity)),
            )
            for (parent_type_id, material_type_id), quantity in sorted(material_totals.items())
            if int(quantity) > 0
        )
        return ProductionPlan(
            root_type_id=root_type_id,
            target_quantity=target_quantity,
            rows=tuple(rows),
            edges=edges,
        )

