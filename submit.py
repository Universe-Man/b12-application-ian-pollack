import hashlib
import hmac
import json
import os
import urllib.request
from datetime import datetime, timezone

# ---------------------------------------------------------------------------
# Configuration – edit these values (or set them as environment variables /
# GitHub Actions secrets where noted)
# ---------------------------------------------------------------------------

NAME = "Ian Pollack"
EMAIL = "ianjpollack@gmail.com"
RESUME_LINK = "https://www.linkedin.com/in/ianjpollack/"
REPOSITORY_LINK = os.environ.get(
    "REPOSITORY_LINK",
    "https://github.com/your-username/your-repo",     # <-- your repo URL
)
ACTION_RUN_LINK = os.environ.get(
    "ACTION_RUN_LINK",
    "",   # injected automatically by the workflow; leave blank here
)

SUBMIT_URL = "https://b12.io/apply/submission"

# Kept in an env var / secret so it's not hardcoded in plain sight
SIGNING_SECRET = os.environ.get("SIGNING_SECRET", "hello-there-from-b12")

# ---------------------------------------------------------------------------
# Build payload
# ---------------------------------------------------------------------------

timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + \
            f"{datetime.now(timezone.utc).microsecond // 1000:03d}Z"

payload = {
    "action_run_link": ACTION_RUN_LINK,
    "email": EMAIL,
    "name": NAME,
    "repository_link": REPOSITORY_LINK,
    "resume_link": RESUME_LINK,
    "timestamp": timestamp,
}

# Compact, alphabetically-sorted, UTF-8-encoded JSON (no extra whitespace)
body_bytes: bytes = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")

# ---------------------------------------------------------------------------
# Compute HMAC-SHA256 signature
# ---------------------------------------------------------------------------

signature = hmac.new(
    SIGNING_SECRET.encode("utf-8"),
    body_bytes,
    hashlib.sha256,
).hexdigest()

x_signature_header = f"sha256={signature}"

# ---------------------------------------------------------------------------
# POST request
# ---------------------------------------------------------------------------

request = urllib.request.Request(
    SUBMIT_URL,
    data=body_bytes,
    headers={
        "Content-Type": "application/json",
        "X-Signature-256": x_signature_header,
    },
    method="POST",
)

print(f"Submitting to {SUBMIT_URL} ...")
print(f"Payload : {body_bytes.decode('utf-8')}")
print(f"X-Signature-256: {x_signature_header}")

with urllib.request.urlopen(request) as response:
    status = response.status
    raw = response.read().decode("utf-8")

print(f"HTTP {status}: {raw}")

result = json.loads(raw)
if result.get("success"):
    print(f"\n✅ Submission accepted!")
    print(f"   Receipt: {result['receipt']}")
else:
    raise RuntimeError(f"Unexpected response: {raw}")
