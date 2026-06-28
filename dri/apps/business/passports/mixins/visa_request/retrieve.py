from rest_framework import mixins
from apps.business.passports.managers import VisaRequestManager


class VisaRequestRetrieveMixin(mixins.RetrieveModelMixin):
    
    queryset = VisaRequestManager.all()