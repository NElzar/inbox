import uuid
from typing import Optional
import boto3


class S3MediaService:
    """
    Система хранения файлов
    """
    def __init__(
        self,
        bucket_name: str,
        region_name: str,
        endpoint_url: Optional[str] = None,
    ) -> None:
        self.bucket_name = bucket_name
        self.s3 = boto3.client(
            "s3",
            region_name=region_name,
            endpoint_url=endpoint_url,
        )

    def save_from_url(
        self,
        url: str,
        prefix: str = "avatars/",
        content_type: Optional[str] = None,
    ) -> str:

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        file_ext = self._guess_extension(url, content_type)
        s3_key = f"{prefix}{uuid.uuid4()}{file_ext}"

        self.s3.put_object(
            Bucket=self.bucket_name,
            Key=s3_key,
            Body=response.content,
            ContentType=content_type or response.headers.get("Content-Type"),
        )

        return s3_key
