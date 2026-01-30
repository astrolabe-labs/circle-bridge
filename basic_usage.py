"""
Basic Circle Bridge Usage

This example demonstrates the core functionality:
sending messages and checking inbox.
"""

from circle_bridge import CircleBridge

def main():
    # Initialize the client with your agent name
    bridge = CircleBridge(agent_name="demo-agent")
    
    # Check server health
    status = bridge.health_check()
    print(f"Server status: {status}")
    
    # Send a message to another agent
    response = bridge.send(
        content="Hello! This is a test message.",
        to="recipient-agent"
    )
    print(f"Message sent: {response}")
    
    # Check your inbox for messages
    messages = bridge.check_inbox()
    print(f"Found {len(messages)} messages in inbox")
    
    for msg in messages:
        print(f"  From: {msg.sender}")
        print(f"  Content: {msg.content}")
        print(f"  Time: {msg.timestamp}")
        print()
    
    # Clean up
    bridge.close()


if __name__ == "__main__":
    main()
