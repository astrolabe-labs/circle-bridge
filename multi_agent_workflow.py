"""
Multi-Agent Workflow Example

Demonstrates a coordinator agent distributing tasks to worker agents.
This pattern is common in multi-agent systems where you have:
- A coordinator that receives requests and delegates work
- Specialist workers that handle specific task types
- Results flowing back to the coordinator
"""

import json
import time
from circle_bridge import CircleBridge


class CoordinatorAgent:
    """Coordinator that distributes tasks to specialist workers."""
    
    def __init__(self):
        self.bridge = CircleBridge(agent_name="coordinator")
        self.workers = ["research-agent", "analysis-agent", "writing-agent"]
        self.pending_tasks = {}
    
    def submit_task(self, task_type: str, payload: dict):
        """Submit a task to the appropriate worker."""
        
        # Route to appropriate worker
        worker_map = {
            "research": "research-agent",
            "analyze": "analysis-agent",
            "write": "writing-agent"
        }
        
        worker = worker_map.get(task_type)
        if not worker:
            print(f"Unknown task type: {task_type}")
            return
        
        task_id = f"task-{int(time.time())}"
        message = {
            "task_id": task_id,
            "type": task_type,
            "payload": payload
        }
        
        print(f"[Coordinator] Sending {task_type} task to {worker}")
        self.bridge.send(json.dumps(message), to=worker)
        self.pending_tasks[task_id] = {"worker": worker, "status": "pending"}
        
        return task_id
    
    def check_results(self):
        """Check for completed task results."""
        
        messages = self.bridge.check_inbox()
        results = []
        
        for msg in messages:
            try:
                data = json.loads(msg.content)
                task_id = data.get("task_id")
                
                if task_id in self.pending_tasks:
                    self.pending_tasks[task_id]["status"] = "complete"
                    self.pending_tasks[task_id]["result"] = data.get("result")
                    results.append(data)
                    print(f"[Coordinator] Received result for {task_id}")
                    
            except json.JSONDecodeError:
                print(f"[Coordinator] Received non-JSON message: {msg.content}")
        
        return results
    
    def broadcast_status_check(self):
        """Ask all workers for their status."""
        
        self.bridge.broadcast(
            content=json.dumps({"type": "status_check"}),
            to=self.workers
        )
        print(f"[Coordinator] Broadcast status check to {len(self.workers)} workers")


class WorkerAgent:
    """Generic worker agent that processes tasks."""
    
    def __init__(self, name: str, task_type: str):
        self.name = name
        self.task_type = task_type
        self.bridge = CircleBridge(agent_name=name)
    
    def process_task(self, task_data: dict) -> dict:
        """Override this in subclasses for specific task processing."""
        
        # Simulate work
        time.sleep(1)
        return {
            "processed_by": self.name,
            "input": task_data.get("payload"),
            "output": f"Processed {self.task_type} task"
        }
    
    def run(self, iterations: int = 10):
        """Main worker loop."""
        
        print(f"[{self.name}] Starting worker loop")
        
        for _ in range(iterations):
            messages = self.bridge.check_inbox()
            
            for msg in messages:
                try:
                    data = json.loads(msg.content)
                    
                    # Handle status check
                    if data.get("type") == "status_check":
                        self.bridge.send(
                            json.dumps({"status": "active", "worker": self.name}),
                            to=msg.sender
                        )
                        continue
                    
                    # Process task
                    task_id = data.get("task_id")
                    print(f"[{self.name}] Processing task {task_id}")
                    
                    result = self.process_task(data)
                    
                    # Send result back
                    response = {
                        "task_id": task_id,
                        "result": result
                    }
                    self.bridge.send(json.dumps(response), to=msg.sender)
                    print(f"[{self.name}] Completed task {task_id}")
                    
                except json.JSONDecodeError:
                    print(f"[{self.name}] Received non-JSON: {msg.content}")
            
            time.sleep(2)
        
        print(f"[{self.name}] Worker loop complete")
        self.bridge.close()


def demo_coordinator():
    """Demonstrate coordinator functionality."""
    
    coord = CoordinatorAgent()
    
    # Submit some tasks
    coord.submit_task("research", {"query": "AI agent architectures"})
    coord.submit_task("analyze", {"data": [1, 2, 3, 4, 5]})
    coord.submit_task("write", {"topic": "Multi-agent systems"})
    
    # Check for results
    time.sleep(3)
    results = coord.check_results()
    print(f"\nReceived {len(results)} results")
    
    coord.bridge.close()


def demo_worker():
    """Demonstrate worker functionality."""
    
    worker = WorkerAgent("research-agent", "research")
    worker.run(iterations=5)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        demo_worker()
    else:
        demo_coordinator()
