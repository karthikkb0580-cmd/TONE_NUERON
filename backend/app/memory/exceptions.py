class MemoryErrorBase(Exception):
    pass


class MemoryUnavailableError(MemoryErrorBase):
    pass


class MemorySerializationError(MemoryErrorBase):
    pass


class MemoryValidationError(MemoryErrorBase):
    pass
