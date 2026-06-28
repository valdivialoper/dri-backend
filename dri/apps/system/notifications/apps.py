from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.system.notifications"
    label = "notifications"

    def ready(self):
        from apps.system.notifications import bus
        from apps.system.notifications.email import handle, Email

        # try:
        #     TasksManager().filter(state=Task.State.EXECUTING).update(state=Task.State.ERROR)
        # except:
        #     pass # we silently catch to avoid error if migrations are not done yet
        bus.subscribe(Email)(handle)
