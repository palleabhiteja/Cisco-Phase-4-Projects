"""Simulated async device probe service."""

import asyncio
from app.models.device import ProbeResult


async def simulate_device_probe(device_id: str) -> ProbeResult:
    """
    Simulate an async device probe without calling real network.
    
    Args:
        device_id: The device to probe.
        
    Returns:
        ProbeResult with simulated reachability data.
    """
    await asyncio.sleep(0.2)
    return ProbeResult(
        device_id=device_id,
        reachable=True,
        simulated=True
    )
