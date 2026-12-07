"""Domain exceptions for NetPulse."""


class DeviceAlreadyExistsError(Exception):
    """Raised when attempting to create a device that already exists."""
    def __init__(self, device_id: str):
        self.device_id = device_id
        super().__init__(f"Device with ID '{device_id}' already exists")


class DeviceNotFoundError(Exception):
    """Raised when attempting to access a non-existent device."""
    def __init__(self, device_id: str):
        self.device_id = device_id
        super().__init__(f"Device with ID '{device_id}' not found")
