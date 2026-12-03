"""Back up all Firestore data (not Storage/media/PDFs) to local JSON files.

Dumps every top-level collection to backups/<timestamp>/<collection>.json,
preserving document IDs. Safe to re-run anytime — each run creates a new
timestamped folder, nothing is overwritten or deleted.

Usage:
    python backup_firestore.py
"""
import json
import os
from datetime import datetime, date

import firebase_admin
from firebase_admin import credentials, firestore

cred = credentials.Certificate("firebase-key.json")
firebase_admin.initialize_app(cred)
db = firestore.client()


def _json_default(obj):
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    return str(obj)


stamp   = datetime.now().strftime("%Y-%m-%d_%H%M%S")
out_dir = os.path.join("backups", stamp)
os.makedirs(out_dir, exist_ok=True)

manifest = {"timestamp": stamp, "collections": {}}

for coll_ref in db.collections():
    name = coll_ref.id
    docs = {doc.id: doc.to_dict() for doc in coll_ref.stream()}
    with open(os.path.join(out_dir, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump(docs, f, indent=2, default=_json_default, ensure_ascii=False)
    manifest["collections"][name] = len(docs)
    print(f"{name}: {len(docs)} docs")

with open(os.path.join(out_dir, "_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

print(f"\nBackup complete -> {out_dir}")
print(f"Total collections: {len(manifest['collections'])}")
print(f"Total documents:   {sum(manifest['collections'].values())}")
