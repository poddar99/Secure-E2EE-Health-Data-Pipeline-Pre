import boto3
import base64
import json
from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Protocol.KDF import HKDF
from Crypto.PublicKey import ECC

class KMSService:
    def __init__(self, ACCESS_KEY_ID, ACCESS_KEY, REGION, KMS_KEY_ID):
        self.kms_client = boto3.client(
            'kms',
            region_name=REGION,
            aws_access_key_id=ACCESS_KEY_ID,
            aws_secret_access_key=ACCESS_KEY
        )
        self.kms_key_id = KMS_KEY_ID

    def reveal_medical_plaintext(self, crypto_blob: dict) -> dict:
        try:
            def b64_strict(data):
                return base64.b64decode(data.strip())

            ciphertext = b64_strict(crypto_blob['ciphertext'])
            nonce = b64_strict(crypto_blob['nonce'])
            tag = b64_strict(crypto_blob['tag'])

            wrapped_key = b64_strict(crypto_blob['wrapped_key'])
            wrap_nonce = b64_strict(crypto_blob['wrap_nonce'])
            wrap_tag = b64_strict(crypto_blob['wrap_tag'])

            ephemeral_pem = crypto_blob['ephemeral_pub_key'].strip()

            # Import and convert ephemeral public key to raw bytes for KMS
            ephemeral_key = ECC.import_key(ephemeral_pem)
            ephemeral_der = ephemeral_key.export_key(format='DER')

            # AWS KMS ECDH
            response = self.kms_client.derive_shared_secret(
                KeyId=self.kms_key_id,
                PublicKey=ephemeral_der,
                KeyAgreementAlgorithm='ECDH'
            )
            shared_secret = response['SharedSecret']

            # IMPORTANT: Match Pi's HKDF parameters as closely as possible
            wrap_key = HKDF(
                master=shared_secret,
                key_len=32,                    # Changed to 32 to match Pi
                salt=b"",
                hashmod=SHA256,
                context=b"medical-packet-wrap" # Added context to match Pi
            )

            print(f"DEBUG: Shared Secret Length: {len(shared_secret)}")
            print(f"DEBUG: Wrap Key Length: {len(wrap_key)}")
            print(f"DEBUG: Wrapped Key Length: {len(wrapped_key)}")
            print(f"DEBUG: Wrap Nonce Length: {len(wrap_nonce)}")

            # Use GCM to match Pi side
            wrap_cipher = AES.new(wrap_key, AES.MODE_GCM, nonce=wrap_nonce)
            aes_session_key = wrap_cipher.decrypt_and_verify(wrapped_key, wrap_tag)

            # Decrypt main payload with GCM
            main_cipher = AES.new(aes_session_key, AES.MODE_GCM, nonce=nonce)
            plaintext_bytes = main_cipher.decrypt_and_verify(ciphertext, tag)

            return json.loads(plaintext_bytes.decode('utf-8'))

        except Exception as e:
            print(f"❌ DECRYPTION ERROR: {type(e).__name__} - {str(e)}")
            raise