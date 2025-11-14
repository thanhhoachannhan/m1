"""Update Order Status Use Case"""
from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.order_repository import IOrderRepository
from ...domain.value_objects.order_status import OrderStatusEnum
from ...domain.exceptions.order_exceptions import OrderNotFoundException


@dataclass
class UpdateOrderStatusCommand:
    """Command for updating order status."""
    order_id: UUID
    new_status: str  # Will be converted to OrderStatusEnum


@dataclass
class UpdateOrderStatusResult:
    """Result of status update."""
    order_id: UUID
    order_number: str
    old_status: str
    new_status: str
    updated_at: str


class UpdateOrderStatusUseCase:
    """Use case for updating order status."""
    
    def __init__(self, order_repository: IOrderRepository):
        self.order_repository = order_repository
    
    async def execute(self, command: UpdateOrderStatusCommand) -> UpdateOrderStatusResult:
        """Execute update status use case."""
        # Find order
        order = await self.order_repository.find_by_id(command.order_id)
        if not order:
            raise OrderNotFoundException(str(command.order_id))
        
        # Store old status
        old_status = str(order.status)
        
        # Update status
        new_status_enum = OrderStatusEnum(command.new_status)
        order.update_status(new_status_enum)
        
        # Save
        updated_order = await self.order_repository.save(order)
        
        return UpdateOrderStatusResult(
            order_id=updated_order.id,
            order_number=updated_order.order_number,
            old_status=old_status,
            new_status=str(updated_order.status),
            updated_at=updated_order.updated_at.isoformat()
        )

