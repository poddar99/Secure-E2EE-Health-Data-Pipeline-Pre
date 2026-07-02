# all the routes related to data ingestion will be written here
# First entry point for the Raspberry Pi data

from flask import Blueprint, current_app, jsonify, request
from pydantic import ValidationError
from ..models.schemas import MasterEnvelope

hearbeat_ingestion_api = Blueprint('hearbeat_ingestion_api', __name__)


@hearbeat_ingestion_api.route("/ingest", methods=["POST"])
def handel_ingesion():
    """
    Orchestrates the blind data ingestion flow.
    """
    try:
        # ============================================================
        # STEP 1: RECEIVE RAW JSON
        # ============================================================
        print("STEP 1: Receiving JSON payload")

        raw_json = request.get_json(force=True)

        if not raw_json:
            return jsonify({
                "error": "Empty or invalid JSON payload"
            }), 400

        print("RAW JSON RECEIVED:", raw_json)

        # ============================================================
        # STEP 2: VALIDATE SCHEMA
        # ============================================================
        print("STEP 2: Validating schema")

        validated_data = MasterEnvelope(**raw_json).model_dump()

        print("SCHEMA VALIDATION SUCCESS")

        # ============================================================
        # STEP 3: FORMAT TIMESTAMP
        # ============================================================
        print("STEP 3: Formatting timestamp")

        formated_data = current_app.mongo_service.format_date(validated_data)

        print("TIMESTAMP FORMATTING SUCCESS")

        # ============================================================
        # STEP 4: INSERT INTO MONGODB
        # ============================================================
        print("STEP 4: Inserting into MongoDB")

        mongo_id = current_app.mongo_service.insert_health_record(formated_data)

        print(f"MONGO INSERT SUCCESS | RECORD ID: {mongo_id}")

        # ============================================================
        # STEP 5: ALERT DISPATCH (ONLY IF CRITICAL)
        # ============================================================
        print("STEP 5: Checking alert status")

        if  formated_data["meta"]["alert"]:                  #Temporary bypass for SNS removed
            print("ALERT STATUS: TRUE | Triggering SNS")

            device_id = formated_data["meta"]["device_id"]
            time_stamp = formated_data["meta"]["event_date"].isoformat()

            current_app.sns.trigger_alert(
                device_id,
                time_stamp,
                mongo_id
            )

            print("SNS ALERT SUCCESS")

        else:
            print("ALERT STATUS: FALSE | No SNS dispatch needed")

        # ============================================================
        # STEP 6: FINAL ACKNOWLEDGEMENT
        # ============================================================
        print("STEP 6: Ingestion completed successfully")

        return jsonify({
            "status": "success",
            "receipt_id": mongo_id
        }), 201

    # ============================================================
    # SCHEMA VALIDATION FAILURE
    # ============================================================
    except ValidationError as ve:
        print("===== SCHEMA VALIDATION FAILURE =====")
        print(str(ve))
        print("=====================================")

        return jsonify({
            "error": "Schema Validation Failed",
            "details": ve.errors()
        }), 400

    # ============================================================
    # SYSTEM FAILURE (Mongo / SNS / Unknown)
    # ============================================================
    except Exception as e:
        import traceback

        print("\n===== INGESTION FAILURE TRACEBACK =====")
        traceback.print_exc()
        print("=======================================\n")

        return jsonify({
            "error": "Internal Orchestration Error",
            "detail": str(e)
        }), 500