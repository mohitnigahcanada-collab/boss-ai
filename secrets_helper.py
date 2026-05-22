"""Read API keys from the GNOME Keyring (Seahorse) at runtime.

Keys are never written to disk or printed — they live in memory only for
the lifetime of the process.
"""
import secretstorage


def get_key(*attr_candidates):
    """Return the first non-empty secret matching any candidate attribute set."""
    conn = secretstorage.dbus_init()
    coll = secretstorage.get_default_collection(conn)
    for attrs in attr_candidates:
        for item in coll.search_items(attrs):
            try:
                secret = item.get_secret().decode("utf-8", "ignore").strip()
                if secret:
                    return secret
            except Exception:
                continue
    raise RuntimeError(f"No key found in keyring for: {attr_candidates}")


def gemini_key():
    return get_key(
        {"service": "gemini-api", "username": "default"},
        {"application": "llmsession", "credential": "gemini_api_key"},
        {"key": "gemini", "service": "nexus-ai"},
    )


def groq_key():
    return get_key(
        {"service": "groq", "username": "default"},
        {"application": "llmsession", "credential": "groq_api_key"},
        {"key": "groq", "service": "nexus-ai"},
    )


def brave_key():
    return get_key(
        {"application": "llmsession", "credential": "brave_api_key"},
        {"name": "api_key", "service": "brave"},
    )
