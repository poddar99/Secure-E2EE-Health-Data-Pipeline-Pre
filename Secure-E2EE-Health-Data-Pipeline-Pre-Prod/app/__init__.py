import sys
from flask import Flask,jsonify
from app.config import app_secrets
# Importing our specialist services (The Muscles)
from app.routes.ingest import hearbeat_ingestion_api
from app.routes.decrypt import decryption_api
from app.services.mongo_services import MongoService
from app.services.kms_service import KMSService
from app.services.sns_service import SNSService

def create_app():
    """
    THE FACTORY: This function assembles all the pieces of our backend engine.
    It wakes up, grabs the secrets, and plugs in the database and cloud services.
    """
    try:
        # 1. Initialize the Flask Core
        app = Flask(__name__)
        # ============================================================
        # 🆕 NEW: HEALTH CHECK ENDPOINTS (Required for AWS App Runner)
        # ============================================================
        @app.route('/health')
        def health_check():
            """
            AWS App Runner pings this endpoint every 10 seconds
            to check if your app is alive. If this doesn't respond with 200 OK,
            App Runner thinks your app is dead and will restart it.
            
            Returns a simple JSON saying "I'm healthy!"
            """
            return jsonify({
                'status': 'healthy',
                'service': 'blind_server',
                'message': 'All systems operational'
            }), 200
        
        @app.route('/')
        def index():
            """
            WHY THIS EXISTS: When someone visits your root URL, they see this
            instead of a 404 error. It's like a "Welcome" sign.
            
            WHAT IT DOES: Returns basic API information
            """
            return jsonify({
                'service': 'Blind Server API',
                'version': 'v1',
                'status': 'running',
                'endpoints': {
                    'health': '/health',
                    'ingestion': '/api/v1/ingest',
                    'decryption': '/api/v1/decrypt'
                }
            }), 200
        app.register_blueprint(hearbeat_ingestion_api,url_prefix='/api/v1')
        app.register_blueprint(decryption_api,url_prefix='/api/v1')
        # 2. PLUGGING IN THE MUSCLES (Dependency Injection)
        # We hand the secrets from our 'Vault' (app_secrets) to each service.
        # We then 'attach' these services directly to the 'app' object.
        # This makes app.mongo, app.sns, etc., available throughout the project.
        
        # Connect to MongoDB Atlas
        app.mongo_service = MongoService(app_secrets.database_uri) #[cite: 40]
        
        # Connect to AWS SNS (The Alarm System)
        app.sns = SNSService(
            app_secrets.aws_access_key_id,
            app_secrets.aws_secret_access_key,
            app_secrets.aws_region,
            app_secrets.aws_sns_topic_arn
        ) #[cite: 41]
        
        # Connect to AWS KMS (The Key Master)
        app.kms = KMSService(
            app_secrets.aws_access_key_id,
            app_secrets.aws_secret_access_key,
            app_secrets.aws_region,
            app_secrets.aws_kms_id
        ) #[cite: 42]
        
        # If we reach here, the engine started perfectly!
        print("✅ BOOTSTRAP SUCCESS: All services initialized and attached.") #[cite: 35]

    except Exception as e:
        # --- THE FAIL-FAST MECHANISM ---
        # If any service fails to connect (e.g., bad internet or wrong keys),
        # we kill the program immediately. It's better to stay 'off' than 
        # to run a broken healthcare system.
        print(f"❌ CRITICAL STARTUP FAILURE: {e}") #[cite: 37]
        sys.exit(1) # This stops the server entirely
        
    return app
    
# --- TEMPORAL TESTING BLOCK ---
# NOTE: This block is currently here for local development testing.
# When the project moves to production, this 'Ignition Key' logic will be
# moved to the dedicated 'run.py' file in the root directory.
"""if __name__ == "__main__":
    # Create the app and turn it on
    create_app().run(debug=True)"""