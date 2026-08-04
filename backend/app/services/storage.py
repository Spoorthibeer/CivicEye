import logging
import os
import tempfile

from app.core.supabase_client import supabase

logger = logging.getLogger(__name__)

RAW_BUCKET = "evidence-raw"
PUBLIC_BUCKET = "evidence-public"


def download_to_temp(bucket: str, path: str) -> str:
    """Download a file from Supabase Storage to a local temp file, returning
    its local path. Caller is responsible for removing it via cleanup_temp_file.
    """
    data = supabase.storage.from_(bucket).download(path)

    suffix = os.path.splitext(path)[1] or ".jpg"
    fd, local_path = tempfile.mkstemp(suffix=suffix)
    with os.fdopen(fd, "wb") as f:
        f.write(data)

    logger.info("Downloaded %s/%s -> %s", bucket, path, local_path)
    return local_path


def upload_file(bucket: str, path: str, local_path: str) -> str:
    """Upload a local file to Supabase Storage at the given bucket path,
    returning that bucket path — the value to store in DB columns such as
    blurred_image_path.
    """
    supabase.storage.from_(bucket).upload(path, local_path, {"upsert": "true"})
    logger.info("Uploaded %s -> %s/%s", local_path, bucket, path)
    return path


def cleanup_temp_file(local_path: str) -> None:
    try:
        os.remove(local_path)
    except OSError:
        logger.warning("Could not remove temp file %s", local_path, exc_info=True)
