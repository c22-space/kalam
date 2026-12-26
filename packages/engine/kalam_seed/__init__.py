"""Kalam seed v0 validator and canonical hash. Stdlib only, no UI dependencies."""

import hashlib
import json
import re

SCHEMA = "kalam/0"
ID_RE = re.compile(r"^KLM-[A-Z]+-[0-9]{3,}$")
HASH_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
STATES = {"provided", "missing", "not_applicable"}

# v0 ontology registry. Only "prd" is known. Field lists are the required keys.
ONTOLOGIES = {
    "prd": ["problem", "users", "goals", "non_goals", "success_metrics"],
}


def canonical_bytes(doc):
    """Canonical form used for hashing: version key removed, sorted keys, compact."""
    body = {k: v for k, v in doc.items() if k != "version"}
    return json.dumps(
        body, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def compute_version(doc):
    return "sha256:" + hashlib.sha256(canonical_bytes(doc)).hexdigest()


def validate(doc):
    """Return a list of error strings. An empty list means valid."""
    errors = []
    if not isinstance(doc, dict):
        return ["document must be a JSON object"]

    if doc.get("schema") != SCHEMA:
        errors.append(f"schema must be {SCHEMA!r}")

    idv = doc.get("id")
    if not isinstance(idv, str) or not ID_RE.match(idv):
        errors.append("id must match ^KLM-[A-Z]+-[0-9]{3,}$")

    onto = doc.get("ontology")
    if onto not in ONTOLOGIES:
        errors.append(f"ontology must be one of {sorted(ONTOLOGIES)}")

    if not isinstance(doc.get("title"), str) or not doc.get("title", "").strip():
        errors.append("title must be a non-empty string")

    parent = doc.get("parent")
    if parent is not None and (not isinstance(parent, str) or not HASH_RE.match(parent)):
        errors.append("parent must be null or a sha256 version string")

    version = doc.get("version")
    if not isinstance(version, str) or not HASH_RE.match(version):
        errors.append("version must be a sha256 version string")
    elif version != compute_version(doc):
        errors.append("version does not match canonical hash of the file")

    fields = doc.get("fields")
    if not isinstance(fields, dict):
        errors.append("fields must be an object")
        return errors

    if onto in ONTOLOGIES:
        for name in ONTOLOGIES[onto]:
            if name not in fields:
                errors.append(f"field {name!r} is required by ontology {onto!r} and has no entry")

    for name, entry in fields.items():
        if not isinstance(entry, dict):
            errors.append(f"field {name!r} must be an object")
            continue
        state = entry.get("state")
        if state not in STATES:
            errors.append(f"field {name!r} has invalid state {state!r}")
            continue
        if state == "provided":
            v = entry.get("value")
            if not isinstance(v, str) or not v.strip():
                errors.append(f"field {name!r} is provided but has no non-empty value")
        else:
            if "value" in entry:
                errors.append(f"field {name!r} is {state} and must not carry a value")

    return errors

