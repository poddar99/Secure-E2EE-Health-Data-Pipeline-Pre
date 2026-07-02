import os
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, field_validator

# --- PATH CONFIGURATION ---
# Define absolute project root to ensure cross-platform path stability
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# Resolve path to the environment variable store (.env)
VAULT_FILE_PATH = os.path.join(PROJECT_ROOT, ".env")

# --- ENVIRONMENT INITIALIZATION ---
# Inject key-value pairs from .env into the process environment
load_dotenv(VAULT_FILE_PATH)


# --- CONFIGURATION SCHEMA ---
# Pydantic model for centralized credential validation and type enforcement
class SecretCredentials(BaseModel):
    database_uri: Optional[str]
    aws_region : Optional[str]
    aws_sns_topic_arn: Optional[str]
    aws_secret_access_key: Optional[str]
    aws_access_key_id: Optional[str]
    aws_kms_id: Optional[str]
    
    
    # --- DATA INTEGRITY VALIDATION ---
    # Custom validator to enforce security constraints on sensitive strings
    @field_validator("database_uri","aws_sns_topic_arn","aws_secret_access_key","aws_access_key_id","aws_kms_id")
    def inspect_keys(cls, secret_value):
        # Ensure variable is present in the environment
        if secret_value is None or not secret_value:
            raise ValueError("Required environment variable missing")
        
        # Guard against malformed strings containing whitespace
        elif " " in secret_value:
            raise ValueError("Credential contains illegal whitespace")
        return secret_value
        
    @field_validator("aws_region")
    def inspect_region(cls,region_key):
        if(region_key is None or region_key!="ap-south-1"):
            raise ValueError("AWS REGION NOT SUPPORTED")
        return region_key


# --- OBJECT INSTANTIATION & VALIDATION EXECUTION ---
# Attempt to build the validated configuration object for app-wide use
try:
    app_secrets = SecretCredentials(
        database_uri=os.getenv("MONGO_URI"),
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        aws_sns_topic_arn=os.getenv("AWS_SNS_TOPIC_ARN"),
        aws_region=os.getenv("AWS_REGION"),
        aws_kms_id=os.getenv("AWS_KMS_ID")
    )
except Exception as error:
    # Fail-fast: Prevent application startup if credentials fail validation
    print(f"BOOTSTRAP_FAILURE: Configuration validation failed: {error}")
    exit(1)