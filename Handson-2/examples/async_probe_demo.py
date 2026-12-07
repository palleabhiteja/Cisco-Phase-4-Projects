"""Demonstration of sequential vs concurrent async I/O waiting."""

from __future__ import annotations
import asyncio
import time
from typing import List
from app.services.probe import simulate_device_probe


async def probe_sequentially(device_ids: List[str]) -> List:
    """
    Probe devices sequentially (one after another).
    
    Args:
        device_ids: List of device IDs to probe.
        
    Returns:
        List of probe results.
    """
    results = []
    for device_id in device_ids:
        result = await simulate_device_probe(device_id)
        results.append(result)
    return results


async def probe_concurrently(device_ids: List[str]) -> List:
    """
    Probe devices concurrently using asyncio.gather.
    
    Args:
        device_ids: List of device IDs to probe.
        
    Returns:
        List of probe results (may be in different order than input).
    """
    tasks = [simulate_device_probe(device_id) for device_id in device_ids]
    return await asyncio.gather(*tasks)


async def main():
    """Run sequential and concurrent probes and compare performance."""
    device_ids = ["RTR-101", "SW-102", "FW-103"]
    
    print("=" * 60)
    print("NetPulse Async Probe Demo: Sequential vs Concurrent")
    print("=" * 60)
    print(f"\nProbing {len(device_ids)} devices: {device_ids}\n")
    
    # Sequential probes
    print("1. Sequential Probes (one at a time)")
    print("-" * 60)
    start = time.perf_counter()
    sequential_results = await probe_sequentially(device_ids)
    sequential_elapsed = time.perf_counter() - start
    
    for result in sequential_results:
        print(f"   {result.device_id}: reachable={result.reachable}, simulated={result.simulated}")
    print(f"   Total time: {sequential_elapsed:.3f} seconds\n")
    
    # Concurrent probes
    print("2. Concurrent Probes (using asyncio.gather)")
    print("-" * 60)
    start = time.perf_counter()
    concurrent_results = await probe_concurrently(device_ids)
    concurrent_elapsed = time.perf_counter() - start
    
    for result in concurrent_results:
        print(f"   {result.device_id}: reachable={result.reachable}, simulated={result.simulated}")
    print(f"   Total time: {concurrent_elapsed:.3f} seconds\n")
    
    # Summary
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"Sequential: {sequential_elapsed:.3f}s")
    print(f"Concurrent: {concurrent_elapsed:.3f}s")
    speedup = sequential_elapsed / concurrent_elapsed if concurrent_elapsed > 0 else 0
    print(f"Speedup: {speedup:.2f}x faster with concurrent execution\n")


if __name__ == "__main__":
    asyncio.run(main())
