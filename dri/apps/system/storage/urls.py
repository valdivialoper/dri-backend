from rest_framework.routers import DefaultRouter

from .views.storage_file_manager import StorageFileManager, StorageDownloadFiles

router = DefaultRouter()
router.register(r"storage", StorageFileManager, basename="storage")
router.register(r"storage/download", StorageDownloadFiles, basename="storagedownload")

urlpatterns = router.urls
