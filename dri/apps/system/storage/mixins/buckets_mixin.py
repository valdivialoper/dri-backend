from typing import Tuple, List
from urllib.parse import urlencode

from django.conf import settings
from minio import Minio
from rest_framework.request import Request

from apps.system.storage.utils.encryption import Encryptor
from shared.utils import reverse_querystring


class BucketMixins:
    def __init__(self):
        """
        Inicia el cliente de Minio
        """
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=False,
        )

    # noinspection PyMethodMayBeStatic
    def _get_bucket_and_file_name(self, name: str) -> Tuple[str, str]:
        """
        Resibe el nombre del documento.
        - name: Nombre del documento

        Retorna:
        Una tupla `(bucket_name, name)` con el mombre del bucket y la ruta del archivo.
        """
        full_name: str = name
        parts: List = full_name.split("/", 1)
        bucket_name: str = parts[0]
        name: str = parts[1] if len(parts) > 1 else ""
        return bucket_name, name

    def url(self, name):
        relative_url = "/config/v1/storage/download/?{}".format(
            urlencode({"object": Encryptor().encrypt(name)})
        )
        return relative_url

    # noinspection PyMethodMayBeStatic
    def get_download_url_by_name(self, name: str, request: Request) -> str:
        try:
            return reverse_querystring(
                view_name="storagedownload-list",
                request=request,
                query_kwargs={"object": Encryptor().encrypt(name)},
            )
        except Exception as e:
            print("error: error al optener la url del archivo \n", f"error : {e}")
