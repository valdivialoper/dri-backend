from django.db import models

from apps.system.storage.minio_storage.minio_custom_storage import MinioCustomStorage


class MinioFileField(models.FileField):

    def __init__(self, verbose_name=None, name=None, upload_to="", **kwargs):
        kwargs.pop("storage", None)
        super().__init__(
            verbose_name, name, upload_to, storage=MinioCustomStorage, **kwargs
        )
