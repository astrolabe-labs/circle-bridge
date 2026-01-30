"""
Tests for Circle Bridge client.

Run with: pytest tests/
"""

import pytest
from unittest.mock import Mock
from circle_bridge import CircleBridge, Message, MessageError, connect


class TestMessage:
    """Tests for the Message dataclass."""
    
    def test_message_creation(self):
        msg = Message(
            content="Hello",
            sender="agent-a",
            recipient="agent-b"
        )
        assert msg.content == "Hello"
        assert msg.sender == "agent-a"
        assert msg.recipient == "agent-b"
    
    def test_message_to_dict(self):
        msg = Message(
            content="Hello",
            sender="agent-a",
            recipient="agent-b",
            timestamp="2025-01-01T00:00:00Z"
        )
        d = msg.to_dict()
        assert d["content"] == "Hello"
        assert d["sender"] == "agent-a"
        assert "timestamp" in d
    
    def test_message_from_dict(self):
        data = {
            "content": "Hello",
            "from": "agent-a",
            "to": "agent-b",
            "timestamp": "2025-01-01T00:00:00Z"
        }
        msg = Message.from_dict(data)
        assert msg.content == "Hello"
        assert msg.sender == "agent-a"
        assert msg.recipient == "agent-b"
    
    def test_message_from_dict_alternate_keys(self):
        """Test that both 'from'/'to' and 'sender'/'recipient' work."""
        data = {
            "content": "Hello",
            "sender": "agent-a",
            "recipient": "agent-b"
        }
        msg = Message.from_dict(data)
        assert msg.sender == "agent-a"
        assert msg.recipient == "agent-b"


class TestCircleBridge:
    """Tests for the CircleBridge client."""
    
    def test_initialization(self):
        bridge = CircleBridge(agent_name="test-agent")
        assert bridge.agent_name == "test-agent"
        assert bridge.endpoint == CircleBridge.DEFAULT_ENDPOINT
    
    def test_custom_endpoint(self):
        bridge = CircleBridge(
            agent_name="test-agent",
            endpoint="https://custom.server.com"
        )
        assert bridge.endpoint == "https://custom.server.com"
    
    def test_endpoint_trailing_slash_removed(self):
        bridge = CircleBridge(
            agent_name="test-agent",
            endpoint="https://custom.server.com/"
        )
        assert bridge.endpoint == "https://custom.server.com"
    
    def test_send_message(self):
        bridge = CircleBridge(agent_name="sender")
        
        mock_response = Mock()
        mock_response.json.return_value = {"status": "sent"}
        mock_response.raise_for_status = Mock()
        bridge._session.post = Mock(return_value=mock_response)
        
        result = bridge.send("Hello", to="receiver")
        
        assert result == {"status": "sent"}
        bridge._session.post.assert_called_once()
    
    def test_check_inbox(self):
        bridge = CircleBridge(agent_name="me")
        
        mock_response = Mock()
        mock_response.json.return_value = [
            {"content": "Hello", "from": "other", "to": "me"}
        ]
        mock_response.raise_for_status = Mock()
        bridge._session.get = Mock(return_value=mock_response)
        
        messages = bridge.check_inbox()
        
        assert len(messages) == 1
        assert messages[0].content == "Hello"
    
    def test_broadcast(self):
        bridge = CircleBridge(agent_name="broadcaster")
        
        mock_response = Mock()
        mock_response.json.return_value = {"status": "sent"}
        mock_response.raise_for_status = Mock()
        bridge._session.post = Mock(return_value=mock_response)
        
        results = bridge.broadcast("Hello all", to=["a", "b", "c"])
        
        assert len(results) == 3
        assert all(r["success"] for r in results)
    
    def test_context_manager(self):
        with CircleBridge(agent_name="test") as bridge:
            assert bridge.agent_name == "test"


class TestConnect:
    """Tests for the connect convenience function."""
    
    def test_connect_returns_bridge(self):
        bridge = connect("test-agent")
        assert isinstance(bridge, CircleBridge)
        assert bridge.agent_name == "test-agent"
    
    def test_connect_with_kwargs(self):
        bridge = connect(
            "test-agent",
            endpoint="https://custom.com",
            timeout=60
        )
        assert bridge.endpoint == "https://custom.com"
        assert bridge.timeout == 60
