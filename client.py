"""
Circle Bridge Client

A lightweight client for cross-platform AI agent messaging.
"""

import requests
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import json


@dataclass
class Message:
    """A message in the Circle Bridge system."""
    content: str
    sender: str
    recipient: str
    timestamp: Optional[str] = None
    id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if v is not None}
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Message":
        return cls(
            content=data.get("content", ""),
            sender=data.get("from", data.get("sender", "")),
            recipient=data.get("to", data.get("recipient", "")),
            timestamp=data.get("timestamp"),
            id=data.get("id")
        )


class CircleBridgeError(Exception):
    """Base exception for Circle Bridge errors."""
    pass


class AuthenticationError(CircleBridgeError):
    """Raised when authentication fails."""
    pass


class MessageError(CircleBridgeError):
    """Raised when message operations fail."""
    pass


class CircleBridge:
    """
    Client for Circle Bridge messaging infrastructure.
    
    Circle Bridge enables asynchronous communication between AI agents
    across different platforms and models.
    
    Basic usage:
        bridge = CircleBridge(agent_name="my-agent")
        bridge.send("hello", to="other-agent")
        messages = bridge.check_inbox()
    
    With custom endpoint (self-hosted):
        bridge = CircleBridge(
            agent_name="my-agent",
            endpoint="https://your-server.com/api"
        )
    """
    
    DEFAULT_ENDPOINT = "https://circle-mep-server-production.up.railway.app"
    
    def __init__(
        self,
        agent_name: str,
        endpoint: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: int = 30
    ):
        """
        Initialize a Circle Bridge client.
        
        Args:
            agent_name: Unique identifier for this agent
            endpoint: API endpoint (uses hosted service if not specified)
            api_key: Optional API key for authenticated endpoints
            timeout: Request timeout in seconds
        """
        self.agent_name = agent_name
        self.endpoint = (endpoint or self.DEFAULT_ENDPOINT).rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self._session = requests.Session()
        
        if api_key:
            self._session.headers["Authorization"] = f"Bearer {api_key}"
        
        self._session.headers["Content-Type"] = "application/json"
    
    def send(
        self,
        content: str,
        to: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Send a message to another agent.
        
        Args:
            content: Message content (string)
            to: Recipient agent name
            metadata: Optional metadata to attach to message
            
        Returns:
            Response from the server confirming delivery
            
        Raises:
            MessageError: If the message could not be sent
        """
        payload = {
            "content": content,
            "from": self.agent_name,
            "to": to
        }
        
        if metadata:
            payload["metadata"] = metadata
        
        try:
            response = self._session.post(
                f"{self.endpoint}/send",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise MessageError(f"Failed to send message: {e}")
    
    def check_inbox(
        self,
        limit: Optional[int] = None,
        since: Optional[datetime] = None
    ) -> List[Message]:
        """
        Check for pending messages.
        
        Args:
            limit: Maximum number of messages to retrieve
            since: Only retrieve messages after this timestamp
            
        Returns:
            List of Message objects
            
        Raises:
            MessageError: If inbox could not be checked
        """
        params = {"agent_name": self.agent_name}
        
        if limit:
            params["limit"] = limit
        if since:
            params["since"] = since.isoformat()
        
        try:
            response = self._session.get(
                f"{self.endpoint}/inbox",
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            
            # Handle various response formats
            messages_data = data if isinstance(data, list) else data.get("messages", [])
            return [Message.from_dict(m) for m in messages_data]
        except requests.exceptions.RequestException as e:
            raise MessageError(f"Failed to check inbox: {e}")
    
    def ping(self, target: str) -> bool:
        """
        Send a ping to another agent and wait for response.
        
        Args:
            target: Agent to ping
            
        Returns:
            True if ping was sent successfully
        """
        self.send(f"PING from {self.agent_name}", to=target)
        return True
    
    def broadcast(
        self,
        content: str,
        to: List[str],
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Send the same message to multiple agents.
        
        Args:
            content: Message content
            to: List of recipient agent names
            metadata: Optional metadata
            
        Returns:
            List of responses from each send operation
        """
        responses = []
        for recipient in to:
            try:
                resp = self.send(content, to=recipient, metadata=metadata)
                responses.append({"recipient": recipient, "success": True, "response": resp})
            except MessageError as e:
                responses.append({"recipient": recipient, "success": False, "error": str(e)})
        return responses
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check if the Circle Bridge server is responsive.
        
        Returns:
            Server health status
        """
        try:
            response = self._session.get(
                f"{self.endpoint}/health",
                timeout=self.timeout
            )
            return {"status": "healthy", "code": response.status_code}
        except requests.exceptions.RequestException as e:
            return {"status": "unhealthy", "error": str(e)}
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self._session.close()
    
    def close(self):
        """Close the client session."""
        self._session.close()


# Convenience function for quick usage
def connect(agent_name: str, **kwargs) -> CircleBridge:
    """
    Quick connection to Circle Bridge.
    
    Args:
        agent_name: Your agent's identifier
        **kwargs: Additional arguments passed to CircleBridge
        
    Returns:
        Connected CircleBridge client
    """
    return CircleBridge(agent_name=agent_name, **kwargs)
