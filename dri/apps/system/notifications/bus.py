from dauto.utils import EventBus, singleton
from pyventus.events import EventLinker, AsyncIOEventEmitter

_emitter = AsyncIOEventEmitter()


def subscribe(klass):
    def inner(callback):
        EventLinker.subscribe(klass, event_callback=callback)
        return callback

    return inner


def dispatch(item):
    _emitter.emit(item)
    return item


@singleton
class CustomEventBus(EventBus):
    pass


__all__ = ["subscribe", "dispatch", "CustomEventBus"]
