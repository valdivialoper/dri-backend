from rest_framework.serializers import FileField

class MinioSerializerFileField(FileField):
    def to_representation(self, file):
        if not file:
            return None
        request = self.parent.context.get('request') if self.parent else None
        
        return file.storage.get_download_url_by_name(name=file.name, request=request)
