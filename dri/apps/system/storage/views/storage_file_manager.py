from apps.business.spp.models.document import DocumentInModel
from django.http import FileResponse, Http404
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import viewsets
from rest_framework.response import Response

from apps.system.storage.services.storage import StorageService
from apps.system.storage.utils.encryption import Encryptor
from shared.utils import reverse_querystring


class StorageFileManager(viewsets.GenericViewSet):
    pagination_class = None
    queryset = DocumentInModel.objects.all()

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="path",
                description="Path encriptado para consultar",
                required=False,
                type=str,
                location=OpenApiParameter.QUERY,
            ),
            OpenApiParameter(
                name="depth",
                description="Profundidad de exploración de carpetas",
                required=True,
                type=int,
                location=OpenApiParameter.QUERY,
            ),
        ],
        responses={
            200: {
                "type": "object",
                "properties": {
                    "root": {"type", "string"},
                    "content": {
                        "type": "object",
                        "properties": {
                            "folders": {
                                "type": "array",
                                "items": {
                                    "oneOf": [{"type": "string"}, {"type": "object"}]
                                },
                            },
                            "files": {"type": "array", "items": {"type": "string"}},
                        },
                    },
                },
            }
        },
        description="Devolver estructura de archivos de una carpeta",
    )
    def list(self, request, *args, **kwargs):
        path = f"spp/{request.query_params.get("path", "")}"
        depth = int(request.query_params.get("depth", 0))

        folder_content = StorageService().get_folder_content_by_url(path, depth)
        folder_content = self.update_path_to_urls(folder_content, request)
        data = (folder_content,)
        return Response(data)

    def update_path_to_urls(self, data, request):
        if isinstance(data, dict):
            if "files" in data:
                files = []
                for file_name in data["files"]:
                    new_file = StorageService().get_object_file_by_name(file_name)
                    new_file["url"] = StorageService().get_download_url_by_file_name(
                        file_name, request
                    )
                    files.append(new_file)
                data["files"] = files

            if "folders" in data:
                data["folders"] = [
                    (
                        {
                            "name": folder.split("/")[-2],
                            "url": reverse_querystring(
                                view_name="storage-list",
                                request=request,
                                query_kwargs={
                                    "depth": 0,
                                    "path": folder.split("/", 1)[1],
                                },
                            ),
                        }
                        if isinstance(folder, str)
                        else self.update_path_to_urls(folder, request)
                    )
                    for folder in data["folders"]
                ]

            if "content" in data:
                self.update_path_to_urls(data["content"], request)
        return data


class StorageDownloadFiles(viewsets.GenericViewSet):
    pagination_class = None
    queryset = DocumentInModel.objects.all()

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="object",
                description="Clave para descargar documento",
                required=False,
                type=str,
                location=OpenApiParameter.QUERY,
            ),
        ],
        responses={
            200: {
                "type": "object",
            }
        },
        description="Devolver archivo",
    )
    def list(self, request, *args, **kwargs):
        obj = request.query_params.get("object")
        path = Encryptor().decrypt(obj)
        file_name = path.split("/")[-1]
        if not path:
            return Response({"error": "Missing 'path' parameter"}, status=400)
        response = StorageService().get_file_by_name(path)
        if response is not None:
            return FileResponse(response, as_attachment=True, filename=file_name)
        else:
            print("Error al obtener el archivo")
            raise Http404("El archivo no se encuentra disponible.")
