import subprocess
import json
import os
from pathlib import Path
import hashlib

def get_file_diff(file_path: str, base_ref: str = "HEAD") -> dict:
    try:
        # Run git diff to retrieve original vs modified disk content
        diff_output = subprocess.check_output(["git", "diff", base_ref, "--", file_path]).decode("utf-8")
        original_output = subprocess.check_output(["git", "show", f"{base_ref}:{file_path}"]).decode("utf-8")
        modified_output = open(file_path, "r").read()

        return {
            "original": original_output,
            "modified": modified_output,
            "diff": diff_output
        }
    except subprocess.CalledProcessError as e:
        return {"error": str(e)}

def get_artifact_diff(artifact_id: str) -> dict:
    try:
        # Load database artifact record
        db_record_path = f"~/.artifacts/{artifact_id}.json"
        db_record_path = os.path.expanduser(db_record_path)
        if not os.path.exists(db_record_path):
            return {"error": f"Database record not found for artifact {artifact_id}"}

        with open(db_record_path, "r") as f:
            db_record = json.load(f)

        # Load workspace file
        workspace_file_path = f"~/workspace/{artifact_id}"
        workspace_file_path = os.path.expanduser(workspace_file_path)
        if not os.path.exists(workspace_file_path):
            return {"error": f"Workspace file not found for artifact {artifact_id}"}

        with open(workspace_file_path, "r") as f:
            workspace_file_content = f.read()

        # Calculate hashes for comparison
        db_record_hash = hashlib.sha256(json.dumps(db_record, sort_keys=True).encode("utf-8")).hexdigest()
        workspace_file_hash = hashlib.sha256(workspace_file_content.encode("utf-8")).hexdigest()

        # Compare database artifact record with workspace file
        if db_record_hash != workspace_file_hash:
            return {
                "diff": json.dumps({
                    "db_record": db_record,
                    "workspace_file": workspace_file_content
                })
            }
        else:
            return {"diff": None}

    except Exception as e:
        return {"error": str(e)}