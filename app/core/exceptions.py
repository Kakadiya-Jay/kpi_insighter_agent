# app/core/exceptions.py

class KPIEngineError(Exception):
    """Base exception for controlled engine errors."""
    def __init__(self, user_message: str, internal_message: str = None):
        super().__init__(internal_message or user_message)
        self.user_message = user_message
        self.internal_message = internal_message or user_message


class ValidationError(KPIEngineError):
    pass


class TimeIntelligenceError(KPIEngineError):
    pass


class DataProcessingError(KPIEngineError):
    pass