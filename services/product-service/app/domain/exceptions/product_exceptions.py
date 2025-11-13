"""
Product Domain Exceptions
Custom exceptions for Product domain logic.
"""


class ProductDomainException(Exception):
    """Base exception for Product domain errors."""
    pass


class DuplicateSKUException(ProductDomainException):
    """Raised when SKU already exists."""
    
    def __init__(self, sku: str):
        self.message = f"SKU '{sku}' đã tồn tại trong hệ thống"
        super().__init__(self.message)


class InvalidPriceException(ProductDomainException):
    """Raised when price validation fails."""
    
    def __init__(self, message: str = "Giá không hợp lệ"):
        self.message = message
        super().__init__(self.message)


class ProductNotFoundException(ProductDomainException):
    """Raised when product is not found."""
    
    def __init__(self, product_id: str):
        self.message = f"Product {product_id} không tồn tại"
        super().__init__(self.message)


class CategoryNotFoundException(ProductDomainException):
    """Raised when category is not found."""
    
    def __init__(self, category_id: str):
        self.message = f"Category {category_id} không tồn tại"
        super().__init__(self.message)


class InsufficientStockException(ProductDomainException):
    """Raised when trying to reduce stock below zero."""
    
    def __init__(self, available: int, requested: int):
        self.message = (
            f"Số lượng không đủ. "
            f"Hiện có: {available}, yêu cầu: {requested}"
        )
        super().__init__(self.message)


class UnauthorizedProductAccessException(ProductDomainException):
    """Raised when user tries to access/modify product they don't own."""
    
    def __init__(self, message: str = "Bạn không có quyền với sản phẩm này"):
        self.message = message
        super().__init__(self.message)


class MaxImagesExceededException(ProductDomainException):
    """Raised when trying to add more than max images."""
    
    def __init__(self, max_images: int = 10):
        self.message = f"Tối đa {max_images} ảnh cho 1 sản phẩm"
        super().__init__(self.message)

