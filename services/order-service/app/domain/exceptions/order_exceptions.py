"""Order Domain Exceptions"""


class OrderDomainException(Exception):
    """Base exception for order domain errors."""
    pass


class OrderNotFoundException(OrderDomainException):
    """Raised when an order is not found."""
    def __init__(self, order_id: str):
        self.order_id = order_id
        super().__init__(f"Order with ID '{order_id}' not found.")


class InvalidOrderStateException(OrderDomainException):
    """Raised when an operation is invalid for current order state."""
    def __init__(self, message: str = "Invalid order state for this operation."):
        super().__init__(message)


class InvalidOrderStatusTransitionException(OrderDomainException):
    """Raised when status transition is not allowed."""
    def __init__(self, current_status: str, new_status: str):
        self.current_status = current_status
        self.new_status = new_status
        super().__init__(
            f"Cannot transition order from '{current_status}' to '{new_status}'."
        )


class InsufficientStockException(OrderDomainException):
    """Raised when product doesn't have enough inventory."""
    def __init__(self, product_id: str, product_name: str, requested: int, available: int):
        self.product_id = product_id
        self.product_name = product_name
        self.requested = requested
        self.available = available
        super().__init__(
            f"Insufficient stock for product '{product_name}'. "
            f"Requested: {requested}, Available: {available}."
        )


class EmptyOrderException(OrderDomainException):
    """Raised when trying to process an order with no items."""
    def __init__(self):
        super().__init__("Cannot process order with no items.")


class DuplicateOrderNumberException(OrderDomainException):
    """Raised when order number already exists."""
    def __init__(self, order_number: str):
        self.order_number = order_number
        super().__init__(f"Order with number '{order_number}' already exists.")


class ProductNotActiveException(OrderDomainException):
    """Raised when product is not active."""
    def __init__(self, product_id: str, product_name: str):
        self.product_id = product_id
        self.product_name = product_name
        super().__init__(f"Product '{product_name}' is not active.")


class VendorNotVerifiedException(OrderDomainException):
    """Raised when vendor is not verified."""
    def __init__(self, vendor_id: str):
        self.vendor_id = vendor_id
        super().__init__(f"Vendor '{vendor_id}' is not verified.")

