"""Circuit Breaker Implementation"""
import time
import logging
from enum import Enum
from dataclasses import dataclass, field
from typing import Callable, Any

logger = logging.getLogger(__name__)


class CircuitState(str, Enum):
    """Circuit breaker states."""
    CLOSED = "closed"       # Normal operation
    OPEN = "open"          # Too many failures, reject requests
    HALF_OPEN = "half_open"  # Testing if service recovered


@dataclass
class CircuitBreaker:
    """
    Circuit Breaker pattern implementation.
    
    States:
    - CLOSED: Normal operation, requests go through
    - OPEN: Service is down, fail fast
    - HALF_OPEN: Testing recovery, limited requests
    
    Configuration:
    - failure_threshold: Number of failures before opening circuit
    - recovery_timeout: Seconds to wait before trying again
    - success_threshold: Successes needed to close circuit from half-open
    """
    
    failure_threshold: int = 5
    recovery_timeout: int = 60  # seconds
    success_threshold: int = 2
    
    state: CircuitState = CircuitState.CLOSED
    failure_count: int = 0
    success_count: int = 0
    last_failure_time: float = 0
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute function through circuit breaker.
        
        Raises:
            Exception: If circuit is OPEN
        """
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                logger.info("🔄 Circuit breaker: Attempting recovery (HALF_OPEN)")
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
            else:
                logger.warning("⚠️  Circuit breaker: OPEN - Failing fast")
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise e
    
    async def call_async(self, func: Callable, *args, **kwargs) -> Any:
        """Execute async function through circuit breaker."""
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                logger.info("🔄 Circuit breaker: Attempting recovery (HALF_OPEN)")
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
            else:
                logger.warning("⚠️  Circuit breaker: OPEN - Failing fast")
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise e
    
    def _on_success(self):
        """Handle successful call."""
        self.failure_count = 0
        
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                logger.info("✅ Circuit breaker: CLOSED (recovered)")
                self.state = CircuitState.CLOSED
                self.success_count = 0
    
    def _on_failure(self):
        """Handle failed call."""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            logger.error(f"❌ Circuit breaker: OPEN (failures: {self.failure_count})")
            self.state = CircuitState.OPEN
        
        if self.state == CircuitState.HALF_OPEN:
            logger.warning("⚠️  Circuit breaker: Back to OPEN (recovery failed)")
            self.state = CircuitState.OPEN
            self.success_count = 0
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt recovery."""
        return (time.time() - self.last_failure_time) >= self.recovery_timeout
    
    def reset(self):
        """Manually reset circuit breaker."""
        logger.info("🔄 Circuit breaker: Manual reset to CLOSED")
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = 0


# Global circuit breakers for each service
user_service_breaker = CircuitBreaker()
product_service_breaker = CircuitBreaker()
order_service_breaker = CircuitBreaker()

