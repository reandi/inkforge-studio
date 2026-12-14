"""Permanent SQLite Anti-Duplicate Registry & Archive Recovery for InkForge Studio.

Guarantees:
- Permanently locks EXPORTED and BANNED designs (never regenerated during normal production)
- Color-blind canonical structure_key lock (rejects recolor-only variations automatically)
- 64-bit Perceptual dHash across 5 symmetries (normal, flip_h, flip_v, rot180, transpose_90)
  plus light/dark inversion check (10 hashes compared against all locked designs)
- Collision-free monotonic IF-XXXXXX sequence allocation (MAX-based, immune to BANNED gaps)
- Explicit connection closing on every operation (zero file-descriptor leak across 500-item batches)
- Manual "Pulihkan dari Arsip ID" deterministic lookup
- Automatic JSON batch backups + Import / Export / SQLite Integrity Check
"""

from __future__ import annotations

import json
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Sequence, Tuple

from .exporter_jpg import hamming_distance_64


DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "registry.sqlite"


class DesignRegistry:
    """Thread-safe permanent SQLite registry for microstock anti-duplication."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path else DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    @contextmanager
    def _session(self) -> Iterator[sqlite3.Connection]:
        """Thread-safe SQLite session that always commits/rolls back and explicitly closes conn."""
        with self._lock:
            conn = self._connect()
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

    def _init_db(self) -> None:
        with self._session() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS designs (
                    design_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL CHECK(status IN ('EXPORTED', 'BANNED')),
                    structure_key TEXT NOT NULL,
                    dhash_normal TEXT NOT NULL,
                    dhash_symmetries_json TEXT NOT NULL,
                    pillar TEXT NOT NULL,
                    category TEXT NOT NULL,
                    sub_concept TEXT NOT NULL,
                    fusion_pair TEXT DEFAULT '',
                    style_engine TEXT NOT NULL,
                    palette_name TEXT NOT NULL,
                    seed INTEGER NOT NULL,
                    ratio TEXT NOT NULL,
                    drop_layout TEXT DEFAULT 'Full-Drop',
                    presentation_mode INTEGER DEFAULT 0,
                    text_mode TEXT DEFAULT 'blank',
                    agency_profile TEXT DEFAULT 'universal',
                    filename_base TEXT DEFAULT '',
                    sha256_eps TEXT DEFAULT '',
                    batch_id TEXT DEFAULT '',
                    params_json TEXT DEFAULT '{}',
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_designs_structure ON designs(structure_key);
                CREATE INDEX IF NOT EXISTS idx_designs_status ON designs(status);

                CREATE TABLE IF NOT EXISTS batches (
                    batch_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    status TEXT NOT NULL,
                    total_target INTEGER NOT NULL,
                    completed_count INTEGER NOT NULL,
                    output_dir TEXT NOT NULL,
                    config_json TEXT NOT NULL,
                    checkpoint_json TEXT DEFAULT '{}'
                );
                """
            )

    def next_sequence_number(self) -> int:
        """Return strictly monotonic MAX(IF-number) + 1 so BANNED/sparse IDs never cause collisions."""
        with self._session() as conn:
            row = conn.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(design_id, 4) AS INTEGER)), 0) + 1 AS nxt "
                "FROM designs WHERE design_id LIKE 'IF-%'"
            ).fetchone()
            return int(row["nxt"]) if row and row["nxt"] is not None else 1

    def check_duplicate(
        self,
        structure_key: str,
        dhashes: Dict[str, int],
        design_id: Optional[str] = None,
        hamming_threshold: int = 3,
    ) -> Tuple[bool, str]:
        """Return (is_duplicate, reason). Strictly rejects:
        1. Matching design_id already EXPORTED or BANNED
        2. Matching color-blind structure_key (recolor rejection)
        3. Any 5-symmetry or light/dark inverted dHash within Hamming threshold (for non-degenerate visual entropy)
        """
        with self._session() as conn:
            if design_id:
                r = conn.execute("SELECT status FROM designs WHERE design_id = ?", (design_id,)).fetchone()
                if r:
                    return True, f"ID {design_id} sudah terkunci dengan status {r['status']}"

            r_struct = conn.execute(
                "SELECT design_id, status FROM designs WHERE structure_key = ? LIMIT 1",
                (structure_key,),
            ).fetchone()
            if r_struct:
                return True, f"Struktur identik (anti-recolor) cocok dengan {r_struct['design_id']} ({r_struct['status']})"

            # Filter out degenerate low-entropy hashes (e.g. nearly blank/flat canvases with <6 or >58 set bits)
            # where 64-bit dHash carries insufficient gradient entropy and structure_key is authoritative.
            cand_hashes = [h for h in dhashes.values() if 6 <= h.bit_count() <= 58]
            if cand_hashes:
                rows = conn.execute("SELECT design_id, status, dhash_normal FROM designs").fetchall()
                for row in rows:
                    try:
                        stored_h = int(row["dhash_normal"], 16)
                    except ValueError:
                        continue
                    pc = stored_h.bit_count()
                    if pc < 6 or pc > 58:
                        continue
                    for ch in cand_hashes:
                        if hamming_distance_64(ch, stored_h) <= hamming_threshold:
                            return True, f"Kemiripan visual/simetri (dHash) cocok dengan {row['design_id']} ({row['status']})"

        return False, ""

    def record_design(
        self,
        design_id: str,
        status: str,
        structure_key: str,
        dhashes: Dict[str, int],
        pillar: str,
        category: str,
        sub_concept: str,
        style_engine: str,
        palette_name: str,
        seed: int,
        ratio: str,
        fusion_pair: str = "",
        drop_layout: str = "Full-Drop",
        presentation_mode: bool = False,
        text_mode: str = "blank",
        agency_profile: str = "universal",
        filename_base: str = "",
        sha256_eps: str = "",
        batch_id: str = "",
        params: Optional[Dict[str, object]] = None,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        dhash_norm = f"{dhashes.get('normal', 0):016x}"
        dhash_sym = json.dumps({k: f"{v:016x}" for k, v in dhashes.items()})
        with self._session() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO designs (
                    design_id, status, structure_key, dhash_normal, dhash_symmetries_json,
                    pillar, category, sub_concept, fusion_pair, style_engine, palette_name,
                    seed, ratio, drop_layout, presentation_mode, text_mode, agency_profile,
                    filename_base, sha256_eps, batch_id, params_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    design_id, status, structure_key, dhash_norm, dhash_sym,
                    pillar, category, sub_concept, fusion_pair, style_engine, palette_name,
                    int(seed), ratio, drop_layout, 1 if presentation_mode else 0, text_mode,
                    agency_profile, filename_base, sha256_eps, batch_id,
                    json.dumps(params or {}), now,
                ),
            )

    def get_design_by_id(self, design_id: str) -> Optional[Dict[str, object]]:
        """Lookup archived design for manual 'Pulihkan dari Arsip ID' recovery."""
        with self._session() as conn:
            row = conn.execute("SELECT * FROM designs WHERE design_id = ?", (design_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["params"] = json.loads(d.get("params_json") or "{}")
            return d

    def get_stats(self) -> Dict[str, object]:
        with self._session() as conn:
            total = conn.execute("SELECT COUNT(*) FROM designs").fetchone()[0]
            exported = conn.execute("SELECT COUNT(*) FROM designs WHERE status='EXPORTED'").fetchone()[0]
            banned = conn.execute("SELECT COUNT(*) FROM designs WHERE status='BANNED'").fetchone()[0]
            batches = conn.execute("SELECT COUNT(*) FROM batches").fetchone()[0]
            recent = [
                dict(r)
                for r in conn.execute(
                    "SELECT design_id, status, pillar, sub_concept, style_engine, palette_name, filename_base, created_at "
                    "FROM designs ORDER BY created_at DESC LIMIT 30"
                ).fetchall()
            ]
        return {
            "total_locked": total,
            "exported_count": exported,
            "banned_count": banned,
            "batch_count": batches,
            "db_path": str(self.db_path),
            "db_size_kb": round(self.db_path.stat().st_size / 1024.0, 1) if self.db_path.exists() else 0.0,
            "recent": recent,
        }

    def verify_integrity(self) -> Tuple[bool, str]:
        with self._session() as conn:
            res = conn.execute("PRAGMA integrity_check;").fetchone()
            ok = bool(res and res[0] == "ok")
            return ok, str(res[0] if res else "unknown")

    def export_backup_json(self, output_path: str | Path) -> int:
        with self._session() as conn:
            designs = [dict(r) for r in conn.execute("SELECT * FROM designs ORDER BY created_at ASC").fetchall()]
            batches = [dict(r) for r in conn.execute("SELECT * FROM batches ORDER BY created_at ASC").fetchall()]
        payload = {
            "schema_version": 1,
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "designs": designs,
            "batches": batches,
        }
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return len(designs)

    def import_backup_json(self, json_path_or_data: str | Path | Dict[str, object]) -> int:
        if isinstance(json_path_or_data, dict):
            payload = json_path_or_data
        else:
            payload = json.loads(Path(json_path_or_data).read_text(encoding="utf-8"))
        designs = payload.get("designs", [])
        imported = 0
        with self._session() as conn:
            for d in designs:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO designs (
                        design_id, status, structure_key, dhash_normal, dhash_symmetries_json,
                        pillar, category, sub_concept, fusion_pair, style_engine, palette_name,
                        seed, ratio, drop_layout, presentation_mode, text_mode, agency_profile,
                        filename_base, sha256_eps, batch_id, params_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        d["design_id"], d["status"], d["structure_key"], d["dhash_normal"],
                        d["dhash_symmetries_json"], d["pillar"], d["category"], d["sub_concept"],
                        d.get("fusion_pair", ""), d["style_engine"], d["palette_name"],
                        int(d["seed"]), d["ratio"], d.get("drop_layout", "Full-Drop"),
                        int(d.get("presentation_mode", 0)), d.get("text_mode", "blank"),
                        d.get("agency_profile", "universal"), d.get("filename_base", ""),
                        d.get("sha256_eps", ""), d.get("batch_id", ""),
                        d.get("params_json", "{}"), d.get("created_at", datetime.now(timezone.utc).isoformat()),
                    ),
                )
                imported += 1
        return imported

    def save_batch_checkpoint(
        self,
        batch_id: str,
        status: str,
        total_target: int,
        completed_count: int,
        output_dir: str,
        config: Dict[str, object],
        checkpoint: Dict[str, object],
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._session() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO batches (
                    batch_id, created_at, status, total_target, completed_count,
                    output_dir, config_json, checkpoint_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    batch_id, now, status, int(total_target), int(completed_count),
                    output_dir, json.dumps(config), json.dumps(checkpoint),
                ),
            )

    def get_batch_checkpoint(self, batch_id: str) -> Optional[Dict[str, object]]:
        with self._session() as conn:
            row = conn.execute("SELECT * FROM batches WHERE batch_id = ?", (batch_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["config"] = json.loads(d["config_json"])
            d["checkpoint"] = json.loads(d["checkpoint_json"])
            return d


def plan_round_robin_items(
    pool_ids: Sequence[str],
    count: int,
    max_per_concept: int = 2,
    seed: int = 42,
) -> List[str]:
    """Anti-similars Round-Robin scheduler: spreads batch evenly across sub-concepts
    (never clustering more than max_per_concept in a single batch unless pool is tiny).
    """
    import random
    if not pool_ids:
        return []
    rng = random.Random(seed)
    shuffled = list(pool_ids)
    rng.shuffle(shuffled)

    out: List[str] = []
    counts: Dict[str, int] = {cid: 0 for cid in shuffled}
    idx = 0
    while len(out) < count:
        progress = False
        for cid in shuffled:
            if len(out) >= count:
                break
            if counts[cid] < max_per_concept:
                out.append(cid)
                counts[cid] += 1
                progress = True
        if not progress:
            max_per_concept += 1
        idx += 1
        if idx > count + 50:
            break
    return out[:count]
