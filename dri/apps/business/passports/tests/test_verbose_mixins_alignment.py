from django.test import SimpleTestCase

from apps.business.passports.managers import (
    PassportManager,
    PassportRequestManager,
    VisaManager,
    VisaRequestManager,
)
from apps.business.passports.mixins.create import PassportCreateMixin
from apps.business.passports.mixins.visa.create import VisaCreateMixin
from apps.business.passports.mixins.visa.update import VisaUpdateMixin
from apps.business.passports.mixins.passport_request.create import (
    PassportRequestCreateMixin,
)
from apps.business.passports.mixins.passport_request.update import (
    PassportRequestUpdateMixin,
)
from apps.business.passports.mixins.visa_request.create import VisaRequestCreateMixin
from apps.business.passports.mixins.visa_request.update import VisaRequestUpdateMixin
from apps.business.passports.mixins.update import PassportUpdateMixin
from apps.business.passports.views.visa import VisaViewSet
from shared.mixins import CreateVerboseModelMixin, UpdateVerboseModelMixin


class VerboseMixinsAlignmentTests(SimpleTestCase):
    def test_create_mixins_use_verbose_shared_flow_without_custom_create(self):
        assert issubclass(PassportCreateMixin, CreateVerboseModelMixin)
        assert issubclass(PassportRequestCreateMixin, CreateVerboseModelMixin)
        assert issubclass(VisaCreateMixin, CreateVerboseModelMixin)
        assert issubclass(VisaRequestCreateMixin, CreateVerboseModelMixin)

        assert "create" not in PassportCreateMixin.__dict__
        assert "create" not in PassportRequestCreateMixin.__dict__
        assert "create" not in VisaCreateMixin.__dict__
        assert "create" not in VisaRequestCreateMixin.__dict__

    def test_update_mixins_use_verbose_shared_flow_without_custom_update_methods(self):
        assert issubclass(PassportUpdateMixin, UpdateVerboseModelMixin)
        assert issubclass(PassportRequestUpdateMixin, UpdateVerboseModelMixin)
        assert issubclass(VisaUpdateMixin, UpdateVerboseModelMixin)
        assert issubclass(VisaRequestUpdateMixin, UpdateVerboseModelMixin)

        assert "update" not in PassportUpdateMixin.__dict__
        assert "partial_update" not in PassportUpdateMixin.__dict__
        assert "update" not in PassportRequestUpdateMixin.__dict__
        assert "partial_update" not in PassportRequestUpdateMixin.__dict__
        assert "update" not in VisaUpdateMixin.__dict__
        assert "partial_update" not in VisaUpdateMixin.__dict__
        assert "update" not in VisaRequestUpdateMixin.__dict__
        assert "partial_update" not in VisaRequestUpdateMixin.__dict__

    def test_mixins_keep_expected_manager_wiring(self):
        assert isinstance(PassportCreateMixin.manager, PassportManager)
        assert isinstance(PassportUpdateMixin.manager, PassportManager)

        assert PassportRequestCreateMixin.manager is PassportRequestManager
        assert PassportRequestUpdateMixin.manager is PassportRequestManager
        assert callable(PassportRequestCreateMixin.manager.create)
        assert callable(PassportRequestUpdateMixin.manager.update)

        assert VisaViewSet.manager is VisaManager
        assert VisaUpdateMixin.manager is VisaManager
        assert callable(VisaViewSet.manager.create)
        assert callable(VisaUpdateMixin.manager.update)

        assert VisaRequestCreateMixin.manager is VisaRequestManager
        assert VisaRequestUpdateMixin.manager is VisaRequestManager
        assert callable(VisaRequestCreateMixin.manager.create)
        assert callable(VisaRequestUpdateMixin.manager.update)
