from schemas import MasterEnvelope
from pydantic import ValidationError

# --- TEST 1: THE PERFECT PASSPORT (Expected Behavior) ---
# This data matches your blueprint exactly.
valid_data = {
    "meta": {
        "device_id": "pi-edge-001",
        "alert": False,
        "timestamp": 1735663159.12
    },
    "crypto": {
        "ciphertext": "secret_blob",
        "nonce": "n123",
        "tag": "t456",
        "wrapped_key": "w789",
        "wrap_nonce": "wn01",
        "wrap_tag": "wt02",
        "ephemeral_pub_key": "epub03"
    }
}

try:
    # Attempting to "Seal" the envelope with correct data
    envelope = MasterEnvelope(**valid_data)
    print("✅ TEST 1 PASSED: Valid data accepted.")
except ValidationError as e:
    print(f"❌ TEST 1 FAILED: {e}")


# --- TEST 2: THE FORBIDDEN GUEST (Security Check) ---
# We are adding an extra field 'malicious_payload' that is NOT in the blueprint.
invalid_data = valid_data.copy()
invalid_data["extra_unauthorized_field"] = "I am sneaking in!"

try:
    # The 'model_config' should catch this and throw an error immediately
    envelope = MasterEnvelope(**invalid_data)
    print("❌ TEST 2 FAILED: Extra field was accidentally accepted!")
except ValidationError as e:
    print("✅ TEST 2 PASSED: Security Guard caught the extra field!")
    # print(e) # Uncomment to see the specific Pydantic error message