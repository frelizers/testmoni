import random

# ProxyRack endpoints
STICKY_HOST = "unmetered.residential.proxyrack.net"
RANDOM_PORTS = list(range(9000, 9051))  # 51 ports (random pool)

# Global tracking of used ports (to avoid duplicates until pool exhausted)
_used_ports = set()

def random_port():
    """Pick a random port from the random pool - avoid duplicates until pool exhausted"""
    global _used_ports
    
    # Reset if all ports used
    if len(_used_ports) >= len(RANDOM_PORTS):
        _used_ports.clear()
    
    # Find unused ports
    available = [p for p in RANDOM_PORTS if p not in _used_ports]
    
    if not available:
        # All ports used, reset and pick
        _used_ports.clear()
        available = RANDOM_PORTS.copy()
    
    # Pick random from available
    port = random.choice(available)
    _used_ports.add(port)
    return port