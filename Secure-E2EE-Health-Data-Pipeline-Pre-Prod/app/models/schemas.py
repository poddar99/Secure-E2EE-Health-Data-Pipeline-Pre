from pydantic import BaseModel, field_validator

# --- 1. THE SMALL BOX: METADATA ---
# This class defines the "outside" info. It’s like the label on a medicine bottle.
class Metadata(BaseModel):
    # What: A unique ID for your Raspberry Pi.
    # Why: So the Cloud knows exactly which device in the field sent the data.
    device_id: str
    
    # What: A True/False flag for emergencies.
    # Why: If a sensor value is dangerous, the Pi sets this to True so the 
    # server can trigger an immediate alert.
    alert: bool
    
    # What: A decimal number representing the time (Unix Timestamp).
    # Why: We use 'float' because time.time() on your Pi gives a long decimal.
    timestamp: float
    
    # --- THE TIME INSPECTOR ---
    # This is a special guard that only watches the 'timestamp' field.
    @field_validator("timestamp")
    def validate_time(cls, key):
        # Why: Time cannot be negative (we can't send data from before 1970!).
        if(key < 0):
            raise ValueError("Invalid Timestamp being generated")
            
        # Why: This number (946684800) is the year 2000. 
        # If the Pi sends a number smaller than this, it means its internal 
        # clock is broken or reset, and the data is unreliable.
        elif key < 946684800: 
            raise ValueError("Invalid Timestamp detected: Pi clock may be reset")
            
        return key
    
    @field_validator("device_id")
    def validate_physical_device(cls,key):
        if not (("edge" in key) and ("pi" in key) and (key.count('-')==2)):
            raise KeyError("UN-AUTHORIZED DEVICE DETECTED")
        return key        

# --- 2. THE PROTECTED CARGO: CRYPTOBLOB ---
# This class holds the "Encrypted Secret." It is the core of your E2EE USP.
class CryptoBlob(BaseModel):
    # Why are these all 'str'?
    # Because these are 'Blobs' (Binary Large Objects) that have been 
    # turned into text. The Cloud should NEVER change these. 
    # By defining them as strings, we ensure they are just "carried" safely.
    ciphertext: str         # The actual encrypted health data
    nonce: str              # The 'Number used once' for the encryption
    tag: str                # The 'Digital Seal' to prove data wasn't tampered with
    wrapped_key: str        # The AES key, encrypted so only the Cloud can open it
    wrap_nonce: str         # Security number for the wrapped key
    wrap_tag: str           # Digital seal for the wrapped key
    ephemeral_pub_key: str  # The temporary key used for this specific exchange
    

# --- 3. THE MASTER ENVELOPE (THE PACKAGE) ---
# This is the final package that the Raspberry Pi sends over the internet.
class MasterEnvelope(BaseModel):
    # What: We 'nest' the Metadata box inside.
    # Why: This tells Pydantic: "Look for a key called 'meta' and make 
    # sure it follows the Metadata rules above."
    meta: Metadata
    
    # What: We 'nest' the CryptoBlob box inside.
    # Why: This tells Pydantic: "Look for a key called 'crypto' and make 
    # sure it has all 7 encrypted parts."
    crypto: CryptoBlob
    
    # --- THE SECURITY LOCK (model_config) ---
    # What: This is the 'Forbid Rule'.
    # Why: Usually, Pydantic is 'chill' and ignores extra data. 
    # By setting extra to 'forbid', we tell the system: 
    # "If there is even ONE extra field that isn't in my blueprint, 
    # reject the whole thing." This prevents 'Shadow Data' attacks.
    model_config = {"extra": "forbid"}