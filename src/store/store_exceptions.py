class StoreException(Exception):
    pass


class StoreSerializationError(StoreException):
    pass


class StoreIntitializationError(StoreException):
    pass


class StoreUpdateError(StoreException):
    pass
