import os


def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes"}


SHARING_ENABLED = _bool("SHARING_ENABLED")
COMMUNITY_ENABLED = _bool("COMMUNITY_ENABLED")
AUTH_GOOGLE_ENABLED = _bool("AUTH_GOOGLE_ENABLED")
TELEMETRY_ENABLED = _bool("TELEMETRY_ENABLED")
REGISTRATION_MODE = os.getenv("REGISTRATION_MODE", "closed")  # closed | invite | open
STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local")  # local | minio | s3
IMAGE_BACKEND = os.getenv("IMAGE_BACKEND", "comfyui")  # comfyui | runpod | mock
DEPLOYMENT_PROFILE = os.getenv("DEPLOYMENT_PROFILE", "local")  # local | hosted
