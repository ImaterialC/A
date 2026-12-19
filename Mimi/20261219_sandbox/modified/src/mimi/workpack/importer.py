"""Response importer for JSON and Markdown Web AI / Agent translation outputs."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from mimi.config import ValidationConfig
from mimi.db.store import WorkspaceStore, utc_now_iso
from mimi.extract.glossary_sync import GlossaryBundle

from .validator import validate_translation

_FENCED_JSON_RE = re.compile(r"```(?:json)?\s*([\s\S]*?)```", re.IGNORECASE)


@dataclass(slots=True)
class ImportResult:
    files_processed: int
    entries_imported: int
    entries_passed: int
    entries_flagged: int
    entries_skipped_unknown: int
    parse_errors: list[str] = field(default_factory=list)
    partial_packs: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "files_processed": self.files_processed,
            "entries_imported": self.entries_imported,
            "entries_passed": self.entries_passed,
            "entries_flagged": self.entries_flagged,
            "entries_skipped_unknown": self.entries_skipped_unknown,
            "parse_errors": self.parse_errors,
            "partial_packs": self.partial_packs,
        }


def extract_json_payload(raw_text: str) -> dict[str, Any] | list[Any]:
    """Parse raw JSON or extract the JSON payload from a Web AI Markdown response."""
    stripped = raw_text.strip()
    if not stripped:
        raise ValueError("Empty response file")
    try:
        return json.loads(stripped, object_pairs_hook=_unique_object)
    except json.JSONDecodeError:
        pass

    blocks = _FENCED_JSON_RE.findall(stripped)
    if len(blocks) != 1:
        raise ValueError("Expected exactly one fenced response")
    for block in blocks:
        try:
            return json.loads(block.strip(), object_pairs_hook=_unique_object)
        except json.JSONDecodeError:
            continue

    raise ValueError("Expected a JSON response or one fenced JSON block")


def _normalize_response_items(
    payload: dict[str, Any] | list[Any],
    default_workpack_id: str,
) -> tuple[str, list[tuple[str, str]]]:
    wp_id = default_workpack_id
    if isinstance(payload, dict):
        wp_id = payload.get("workpack_id", default_workpack_id)
        if "translations" in payload and "entries" in payload:
            raise ValueError("Ambiguous response containers")
        if "translations" in payload or "entries" in payload:
            items = payload.get("translations", payload.get("entries"))
        else:
            items = [{"entry_id": k, "en": v} for k, v in payload.items() if k != "workpack_id"]
    else:
        items = payload
    if not isinstance(wp_id, str) or not wp_id or not isinstance(items, list) or not items:
        raise ValueError("Missing workpack ID or empty translation list")
    pairs: dict[str, str] = {}
    for item in items:
        if not isinstance(item, dict) or ("en" in item and "translation" in item):
            raise ValueError("Malformed translation item")
        eid = item.get("entry_id")
        en = item.get("en", item.get("translation"))
        if not isinstance(eid, str) or not eid or eid in pairs or not isinstance(en, str):
            raise ValueError("Expected unique string entry IDs and string translations")
        en.encode("utf-8")
        pairs[eid] = en
    return wp_id, list(pairs.items())


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON object key")
    return result


def _preflight(store: WorkspaceStore, wp_id: str, pairs: list[tuple[str, str]]):
    conn = store.conn
    meta = {
        r["entry_id"]: r
        for r in conn.execute(
            "SELECT entry_id,source_sha256,linked_entries_json FROM workpack_items WHERE workpack_id=?",
            (wp_id,),
        )
    }
    if not meta:
        raise ValueError("Unknown or empty workpack")
    seen: set[str] = set()
    targets = []
    for eid, en in pairs:
        if eid not in meta:
            raise ValueError("Response contains an ID outside its workpack")
        item = meta[eid]
        linked = json.loads(item["linked_entries_json"], object_pairs_hook=_unique_object)
        if linked == []:  # Legacy, before deduplication.
            linked = [dict(item)]
        if not isinstance(linked, list) or not all(isinstance(t, dict) for t in linked):
            raise ValueError("Malformed linked entries")
        if not any(
            t.get("entry_id") == eid and t.get("source_sha256") == item["source_sha256"] for t in linked
        ):
            raise ValueError("Representative missing from linked entries")
        for link in linked:
            target = link.get("entry_id")
            expected = link.get("source_sha256")
            if not isinstance(target, str) or target in seen or not expected:
                raise ValueError("Invalid or duplicate linked entry")
            seen.add(target)
            row = conn.execute(
                "SELECT e.*,t.status AS prior_status,t.origin AS prior_origin,t.en_text AS prior_en FROM entries e "
                "LEFT JOIN translations t ON t.entry_id=e.entry_id WHERE e.entry_id=?",
                (target,),
            ).fetchone()
            if not row or row["presence_status"] != "ACTIVE" or expected != row["source_sha256"]:
                raise ValueError("Missing, removed or changed source. Split again.")
            if row["prior_status"] == "APPROVED" or row["prior_origin"] == "human":
                raise ValueError("Human or approved translation is protected")
            prior = str(row["prior_en"] or "")
            if link.get("prior_en_sha256") != hashlib.sha256(prior.encode("utf-8")).hexdigest():
                # Older v2 packs lack a baseline. Only fill empty slots or repeat the same text.
                if prior != en.strip() and ("prior_en_sha256" in link or prior):
                    raise ValueError("Translation changed since split. Split again.")
            targets.append((dict(row), en, expected))
    return targets, len(pairs) == len(meta)


def import_responses(
    *,
    store: WorkspaceStore,
    responses_dir: Path,
    glossary: GlossaryBundle,
    val_config: ValidationConfig,
    origin: str = "web_ai",
    promote_clean: bool = False,
    expected_packs: set[str] | None = None,
) -> ImportResult:
    """Import all .json and .md response files from responses_dir and run 7-Gate validation."""
    if not responses_dir.is_dir():
        return ImportResult(0, 0, 0, 0, 0, [f"Responses directory not found: {responses_dir}"])

    files = sorted(
        p for p in responses_dir.rglob("*") if p.is_file() and p.suffix.lower() in (".json", ".md")
    )
    if not files:
        return ImportResult(0, 0, 0, 0, 0, [])

    now = utc_now_iso()
    files_processed = 0
    entries_imported = 0
    entries_passed = 0
    entries_flagged = 0
    entries_skipped_unknown = 0
    parse_errors: list[str] = []

    partial_packs = 0
    processed: set[str] = set()
    with store.transaction() as conn:
        for resp_file in files:
            try:
                payload = extract_json_payload(resp_file.read_text(encoding="utf-8-sig"))
                wp_id, pairs = _normalize_response_items(payload, resp_file.stem)
            except Exception as exc:
                parse_errors.append(f"{resp_file.name}: {exc}")
                continue

            try:
                if expected_packs is not None and wp_id not in expected_packs:
                    continue
                if wp_id in processed:
                    raise ValueError("Multiple responses for one workpack")
                targets, complete = _preflight(store, wp_id, pairs)
            except (TypeError, ValueError) as exc:
                parse_errors.append(f"{resp_file.name}: {exc}")
                continue
            processed.add(wp_id)
            partial_packs += int(not complete)
            files_processed += 1
            all_clean = True
            for entry, en_text, expected in targets:
                vres = validate_translation(
                    entry=entry,
                    en_text=en_text,
                    glossary=glossary,
                    val_config=val_config,
                    store=store,
                    expected_source_sha=expected,
                )
                status = "REVIEWED" if promote_clean else "DRAFT"
                if vres.ok:
                    entries_passed += 1
                else:
                    status = "FLAGGED"
                    entries_flagged += 1
                    all_clean = False
                store.upsert_translation(
                    entry_id=entry["entry_id"],
                    source_sha256=expected,
                    en_text=en_text.strip(),
                    status=status,
                    origin=origin,
                    origin_ref=resp_file.name,
                    validation=vres.to_dict(),
                    now_iso=now,
                )
                entries_imported += 1
            wp_status = "VALIDATED" if all_clean and complete else "IMPORTED"
            conn.execute(
                "UPDATE workpacks SET status = ?, imported_at = ? WHERE workpack_id = ?",
                (wp_status, now, wp_id),
            )

    if expected_packs is not None and expected_packs - processed:
        parse_errors.append(f"Missing responses for {len(expected_packs - processed)} workpack(s)")
    return ImportResult(
        partial_packs=partial_packs,
        files_processed=files_processed,
        entries_imported=entries_imported,
        entries_passed=entries_passed,
        entries_flagged=entries_flagged,
        entries_skipped_unknown=entries_skipped_unknown,
        parse_errors=parse_errors,
    )
