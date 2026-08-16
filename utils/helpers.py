from datetime import datetime, timezone

def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

def require(state, keys):
    return [key for key in keys if state.get(key) is None]

def normalize_weights(weights):
    total = sum(weights.values())
    return {k: v / total for k, v in weights.items()} if total else weights
