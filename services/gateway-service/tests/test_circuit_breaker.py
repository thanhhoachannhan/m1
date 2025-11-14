"""Unit tests for Circuit Breaker"""
import pytest
import time

from app.services.circuit_breaker import CircuitBreaker, CircuitState


class TestCircuitBreaker:
    """Tests for Circuit Breaker."""
    
    def test_initial_state_is_closed(self):
        """Test initial circuit state is closed."""
        breaker = CircuitBreaker()
        assert breaker.state == CircuitState.CLOSED
    
    def test_successful_call(self):
        """Test successful function call."""
        breaker = CircuitBreaker()
        
        def successful_func():
            return "success"
        
        result = breaker.call(successful_func)
        assert result == "success"
        assert breaker.state == CircuitState.CLOSED
        assert breaker.failure_count == 0
    
    def test_failed_call_increments_failure_count(self):
        """Test failed call increments failure count."""
        breaker = CircuitBreaker(failure_threshold=3)
        
        def failing_func():
            raise Exception("Service error")
        
        with pytest.raises(Exception):
            breaker.call(failing_func)
        
        assert breaker.failure_count == 1
    
    def test_circuit_opens_after_threshold(self):
        """Test circuit opens after failure threshold."""
        breaker = CircuitBreaker(failure_threshold=3)
        
        def failing_func():
            raise Exception("Service error")
        
        # Fail 3 times
        for _ in range(3):
            try:
                breaker.call(failing_func)
            except:
                pass
        
        assert breaker.state == CircuitState.OPEN
    
    def test_open_circuit_rejects_calls(self):
        """Test open circuit rejects calls immediately."""
        breaker = CircuitBreaker(failure_threshold=2)
        
        def failing_func():
            raise Exception("Service error")
        
        # Open the circuit
        for _ in range(2):
            try:
                breaker.call(failing_func)
            except:
                pass
        
        assert breaker.state == CircuitState.OPEN
        
        # Next call should fail fast
        with pytest.raises(Exception, match="Circuit breaker is OPEN"):
            breaker.call(failing_func)
    
    def test_circuit_transitions_to_half_open(self):
        """Test circuit transitions to half-open after timeout."""
        breaker = CircuitBreaker(
            failure_threshold=2,
            recovery_timeout=1  # 1 second
        )
        
        def failing_func():
            raise Exception("Service error")
        
        # Open the circuit
        for _ in range(2):
            try:
                breaker.call(failing_func)
            except:
                pass
        
        assert breaker.state == CircuitState.OPEN
        
        # Wait for recovery timeout
        time.sleep(1.5)
        
        # Next call should attempt recovery
        try:
            breaker.call(failing_func)
        except:
            pass
        
        # Should have attempted half-open
        # (Will go back to OPEN since call failed)
        assert breaker.state == CircuitState.OPEN
    
    def test_half_open_closes_after_successes(self):
        """Test half-open circuit closes after successful calls."""
        breaker = CircuitBreaker(
            failure_threshold=2,
            success_threshold=2,
            recovery_timeout=1
        )
        
        # Open the circuit
        def failing_func():
            raise Exception("Error")
        
        for _ in range(2):
            try:
                breaker.call(failing_func)
            except:
                pass
        
        assert breaker.state == CircuitState.OPEN
        
        # Wait and transition to half-open
        time.sleep(1.5)
        breaker.state = CircuitState.HALF_OPEN
        breaker.success_count = 0
        
        # Successful calls
        def successful_func():
            return "OK"
        
        for _ in range(2):
            breaker.call(successful_func)
        
        assert breaker.state == CircuitState.CLOSED
    
    def test_manual_reset(self):
        """Test manual reset of circuit breaker."""
        breaker = CircuitBreaker(failure_threshold=2)
        
        def failing_func():
            raise Exception("Error")
        
        # Open the circuit
        for _ in range(2):
            try:
                breaker.call(failing_func)
            except:
                pass
        
        assert breaker.state == CircuitState.OPEN
        
        # Manual reset
        breaker.reset()
        
        assert breaker.state == CircuitState.CLOSED
        assert breaker.failure_count == 0

