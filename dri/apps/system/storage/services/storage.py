from typing import Dict, Optional

from minio import S3Error

from apps.system.storage.mixins.buckets_mixin import BucketMixins


class StorageService(BucketMixins):

    def create_bucket(self, bucket_name: str) -> bool:
        """
        Crea un bucket a partir de un nombre
        - bucket_name: Nombre del bucket

        Return:
        - Retorna verdadero o falso si la tarea se completo o no
        """
        try:
            if not self.client.bucket_exists(bucket_name):
                self.client.make_bucket(bucket_name)
                return True
            else:
                return True
        except Exception as e:
            print("Errors on create buckets", e)
            return False

    def get_folder_content_by_url(self, path: str, deep: int) -> Dict:
        """
        Otiene la información dentro de una carpeta o buckte a partir de la de la dirección o nombre

        - path: Dirección o nombre
         - Extructura: "bucket_name/folder_name/.."
        - deep: Cuantos niveles de profuncidad de carpetas se desea decolver

        Return:
        - Retorna un json con la infomacón de la carpeta o bucket solicitados
        - json:

        {
            "root": <dirección de la carpeta solicitada>: str,
            "folders": [<dirección de carpeta interna>: str | json,],
            "files": [<dirección de archivo interno>: str,]
        }
        """
        bucket_name, name = self._get_bucket_and_file_name(path)
        objetos = self.client.list_objects(bucket_name, prefix=name, recursive=False)
        folder_content = {}
        folder_content["root"] = path
        folder_content["content"] = {
            "folders": [],
            "files": [],
        }
        for obj in objetos:
            obj_name = obj.object_name
            if obj_name[-1] == "/":
                folder: str
                if deep > 0:
                    folder = self.get_folder_content_by_url(
                        bucket_name + "/" + obj_name, deep - 1
                    )
                else:
                    folder = bucket_name + "/" + obj_name
                folder_content["content"]["folders"].append(folder)
            else:
                folder_content["content"]["files"].append(bucket_name + "/" + obj_name)
        return folder_content

    def get_object_file_by_name(self, name: str) -> Optional[Dict]:
        name_ = name
        bucket_name, name = self._get_bucket_and_file_name(name)
        try:
            props = self.client.stat_object(bucket_name, name)
            props = vars(props)
            data = {
                "name": props["_object_name"].split("/")[-1],
                "size": props["_size"],
                "modified": props["_last_modified"],
            }
            return data
        except S3Error as e:
            print("Error al obtener metadatos por nombre:", e)
            return None

    def get_file_by_name(self, name: str):
        bucket_name, name = self._get_bucket_and_file_name(name)
        try:
            response = self.client.get_object(bucket_name, name)
            return response
        except Exception as e:
            print("Error al optener el archivo", e)
            return None
