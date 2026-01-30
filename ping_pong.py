"""
Ping-Pong Example

Demonstrates two agents communicating back and forth.
Run this script in two terminals with different agent names.

Terminal 1: python ping_pong.py alice
Terminal 2: python ping_pong.py bob
"""

import sys
import time
from circle_bridge import CircleBridge


def run_agent(my_name: str, partner_name: str):
    """Run an agent that sends pings and responds to pongs."""
    
    bridge = CircleBridge(agent_name=my_name)
    print(f"[{my_name}] Connected to Circle Bridge")
    
    # Send initial ping
    print(f"[{my_name}] Sending ping to {partner_name}")
    bridge.send(f"PING from {my_name}", to=partner_name)
    
    # Main loop - check for messages and respond
    try:
        while True:
            messages = bridge.check_inbox()
            
            for msg in messages:
                print(f"[{my_name}] Received: {msg.content}")
                
                # Respond to PINGs with PONGs
                if "PING" in msg.content:
                    time.sleep(1)  # Small delay for readability
                    print(f"[{my_name}] Sending PONG to {msg.sender}")
                    bridge.send(f"PONG from {my_name}", to=msg.sender)
                
                # Respond to PONGs with PINGs
                elif "PONG" in msg.content:
                    time.sleep(1)
                    print(f"[{my_name}] Sending PING to {msg.sender}")
                    bridge.send(f"PING from {my_name}", to=msg.sender)
            
            time.sleep(2)  # Poll every 2 seconds
            
    except KeyboardInterrupt:
        print(f"\n[{my_name}] Shutting down")
        bridge.close()


def main():
    if len(sys.argv) < 2:
        print("Usage: python ping_pong.py <agent_name> [partner_name]")
        print("Example: python ping_pong.py alice bob")
        sys.exit(1)
    
    my_name = sys.argv[1]
    partner_name = sys.argv[2] if len(sys.argv) > 2 else ("bob" if my_name == "alice" else "alice")
    
    run_agent(my_name, partner_name)


if __name__ == "__main__":
    main()
