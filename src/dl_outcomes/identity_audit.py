"""Keep historical identity checks meaningful when a reviewed state expands."""
import hashlib
import json

EXPANSION = 'config/research_migrations/great_lakes_2026_11_05.json'


def fingerprint(ids):
    return hashlib.sha256(json.dumps(sorted(ids), separators=(',', ':')).encode()).hexdigest()


def preserved_identity_fingerprint(root, table, state, current_ids, expected):
    """Check the original set, with additions checked by the new batch audit.

    An expansion can narrow an old comparison only when its saved original IDs
    reproduce that old audit's independently frozen checksum. Missing/replaced
    original IDs still fail. Other states retain exact-set checks.
    """
    # Later source-backed tracks are separately validated by the registry
    # additions migration. Remove only the exact IDs declared in that journal,
    # never any arbitrary new candidate or an original source identity.
    if table == 'programs':
        from .program_additions import identities, read_records
        added = {identities(r['school_id'], r['program_key'])[0]
                 for _, records in read_records(root) for r in records}
        current_ids = set(current_ids) - added
    path = root / EXPANSION
    if path.exists():
        config = json.loads(path.read_text())
        original = config.get('expanded_state_original_ids', {}).get(table, {}).get(state)
        if original is not None and fingerprint(original) == expected:
            return fingerprint(set(current_ids) & set(original))
    return fingerprint(current_ids)
