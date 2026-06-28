from typing import Dict, Any

from django.core.files import File
from django.core.files.storage import Storage
from django.core.files.utils import validate_file_name
from minio.commonconfig import Tags
from minio.error import S3Error

from apps.system.storage.mixins.buckets_mixin import BucketMixins


class MinioCustomStorage(BucketMixins, Storage):

    def _save(self, name, content):
        name_copy = name
        try:
            bucket_name, name = self._get_bucket_and_file_name(name)

            self.client.put_object(
                bucket_name=bucket_name,
                object_name=name,
                data=content.file,
                length=content.size,
            )
        except Exception as e:
            print("Error al crear el documento", e)
        return name_copy

    def delete(self, name):
        pass

    def save(self, name, content, max_length=None):
        """
        Save new content to the file specified by name. The content should be
        a proper File object or any Python file-like object, ready to be read
        from the beginning. Ignore alternative file name
        """
        # Get the proper name for the file, as it will actually be saved.
        if name is None:
            name = content.name

        if not hasattr(content, "chunks"):
            content = File(content, name)

        # name = self.get_available_name(name, max_length)
        name = self._save(name, content)
        # Ensure that the name returned from the storage system is still valid.
        validate_file_name(name, allow_relative_path=True)
        return name

    def size(self, name):
        try:
            bucket_name, name = self._get_bucket_and_file_name(name)
            stat = self.client.stat_object(bucket_name, name)
            return stat.size
        except S3Error as e:
            print(f"Error al obtener el tamaño del archivo: {e}")
            return 0

    def exists(self, name):
        try:
            bucket_name, file_name = self._get_bucket_and_file_name(name)
            return self.client.stat_object(bucket_name, file_name) is not None
        except S3Error as e:
            if e.code == "NoSuchKey":
                return False
            else:
                raise

    # noinspection PyMethodMayBeStatic
    def _format_tags(self, tags: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format tags previous saving

        :param tags:
        :return:
        """
        for k, v in tags.items():
            if (
                not isinstance(v, str)
                or not isinstance(v, int)
                or not isinstance(v, float)
                or not isinstance(v, bool)
            ):
                tags[k] = str(v)

        return tags

    def set_tags(self, name: str, tags: Dict[str, Any]) -> bool:
        """
        Asigna un etiquetado a un documento

        - name: nombre del documento segun el modelo
        - tags: etiquetado de tipo diccionario

        Return:
        - Retorna verdadero o falso dependiendo de si se pudo o no realizar la asignación
        """
        try:
            bucket, name = self._get_bucket_and_file_name(name)

            obj_tags = Tags.new_object_tags()
            for key, value in self._format_tags({"program": 2}).items():
                obj_tags[key] = value

            self.client.set_object_tags(bucket, name, obj_tags)
            return True
        except S3Error as e:
            return False

    def get_alternative_name(self, file_root, file_ext):
        return f"{file_root}{file_ext}"
