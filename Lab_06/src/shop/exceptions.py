class ShopValidationError(ValueError):
    """Raised when shop data is invalid."""


class MalformedProductRecordError(ShopValidationError):
    """Raised when an imported product record cannot be parsed."""
