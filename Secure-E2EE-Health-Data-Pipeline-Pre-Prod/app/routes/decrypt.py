from flask import Blueprint,current_app,jsonify,request
from pydantic import ValidationError
from ..models.schemas import CryptoBlob

decryption_api=Blueprint('decryption_api',__name__)

@decryption_api.route("/decrypt", methods=["POST"])
def handle_decryption():
    """Method that verify the schema that it gets from the MongoDB"""
    try:
        raw_cyptoblob=request.get_json().get('crypto')
        validate_cryptoblob=CryptoBlob(**raw_cyptoblob).model_dump()
        
        plaintext_vitals=current_app.kms.reveal_medical_plaintext(validate_cryptoblob)
        
        return jsonify({"status":"success","vitals":plaintext_vitals})
        
    except ValidationError as ve:
        return jsonify({
            "error": "Schema Validation Failed",
            "details": ve.errors()
        }), 400
    except Exception as e:
        print(f"❌ DECRYPTION CRASH: {str(e)}")
        return jsonify({
            "error": "Internal Decrypion error"
        }), 500