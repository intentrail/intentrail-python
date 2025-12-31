# intentrail

Python SDK for creating, validating, and verifying IntentRail manifests.

## Installation

```bash
pip install intentrail
```

## Usage

### Validation

```python
from intentrail import IntentManifest, verify_intent, VerifyOptions

# Parse from JSON
import json
with open("intent.json") as f:
    data = json.load(f)

manifest = IntentManifest(**data)

# Verify
result = verify_intent(manifest)
if result.ok:
    print("Intent is valid")
else:
    for error in result.errors:
        print(f"Error: {error.message}")
```

### Hashing

```python
from intentrail import hash_manifest, canonicalize_manifest
from intentrail.hash import hash_manifest_hex

# Get canonical form
canonical = canonicalize_manifest(manifest)

# Get SHA-256 hash
hash_hex = hash_manifest_hex(manifest)
print(f"Hash: {hash_hex}")
```

### CLI

```bash
# Validate an intent
intentrail validate intent.json

# Hash an intent
intentrail hash intent.json

# Get canonical form
intentrail canonicalize intent.json
```

## Cross-SDK Compatibility

The canonicalization and hashing produce identical output to the TypeScript and Rust SDKs.

## License

MIT

