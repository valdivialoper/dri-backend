from axes.models import AccessAttempt, AccessFailureLog

from shared.managers import ModelManager


class _AccessAttemptManager(ModelManager, model=AccessAttempt):
    pass


class _AccessFailureLog(ModelManager, model=AccessFailureLog):
    pass


AccessFailureLogManager = _AccessFailureLog()
AccessAttemptManager = _AccessAttemptManager()
