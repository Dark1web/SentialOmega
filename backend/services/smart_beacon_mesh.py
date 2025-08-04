import json
import logging
import time
import uuid
from typing import Dict, List, Optional, Set
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import threading
import queue

@dataclass
class BeaconNode:
    node_id: str
    device_type: str  # 'mobile', 'tablet', 'laptop', 'iot_device'
    location: Dict  # {'lat': float, 'lng': float}
    has_internet: bool
    battery_level: float
    last_seen: datetime
    capabilities: List[str]  # ['sos_relay', 'gps', 'bluetooth', 'wifi']
    emergency_messages: List[Dict]

@dataclass
class EmergencyMessage:
    message_id: str
    sender_id: str
    message_type: str  # 'sos', 'location_update', 'status_update'
    content: Dict
    timestamp: datetime
    priority: str  # 'critical', 'high', 'medium', 'low'
    ttl: int  # time to live in seconds
    hops: int  # number of hops through mesh
    max_hops: int = 10

class SmartBeaconMesh:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Mesh network state
        self.nodes: Dict[str, BeaconNode] = {}
        self.mesh_topology: Dict[str, Set[str]] = {}  # node_id -> connected_nodes
        self.message_queue = queue.Queue()
        self.running = False
        
        # Mesh configuration
        self.max_message_ttl = 3600  # 1 hour
        self.max_hops = 10
        self.beacon_interval = 30  # seconds
        self.cleanup_interval = 300  # 5 minutes
        
        # Start mesh network
        self._start_mesh_network()
    
    def _start_mesh_network(self):
        """Start the mesh network services"""
        self.running = True
        
        # Start background threads
        threading.Thread(target=self._beacon_service, daemon=True).start()
        threading.Thread(target=self._message_relay_service, daemon=True).start()
        threading.Thread(target=self._cleanup_service, daemon=True).start()
        
        self.logger.info("Smart Beacon Mesh network started")
    
    def register_node(self, 
                     device_type: str,
                     location: Dict,
                     has_internet: bool = False,
                     battery_level: float = 100.0,
                     capabilities: List[str] = None) -> str:
        """Register a new node in the mesh network"""
        
        node_id = str(uuid.uuid4())
        
        if capabilities is None:
            capabilities = ['sos_relay', 'gps']
        
        node = BeaconNode(
            node_id=node_id,
            device_type=device_type,
            location=location,
            has_internet=has_internet,
            battery_level=battery_level,
            last_seen=datetime.now(),
            capabilities=capabilities,
            emergency_messages=[]
        )
        
        self.nodes[node_id] = node
        self.mesh_topology[node_id] = set()
        
        self.logger.info(f"Registered node {node_id} ({device_type}) at {location}")
        return node_id
    
    def update_node_status(self, 
                          node_id: str,
                          location: Dict = None,
                          has_internet: bool = None,
                          battery_level: float = None) -> bool:
        """Update node status"""
        
        if node_id not in self.nodes:
            return False
        
        node = self.nodes[node_id]
        
        if location is not None:
            node.location = location
        if has_internet is not None:
            node.has_internet = has_internet
        if battery_level is not None:
            node.battery_level = battery_level
        
        node.last_seen = datetime.now()
        
        self.logger.debug(f"Updated node {node_id} status")
        return True
    
    def send_sos_message(self, 
                        sender_id: str,
                        emergency_data: Dict,
                        priority: str = "critical") -> str:
        """Send SOS message through mesh network"""
        
        message_id = str(uuid.uuid4())
        
        message = EmergencyMessage(
            message_id=message_id,
            sender_id=sender_id,
            message_type="sos",
            content=emergency_data,
            timestamp=datetime.now(),
            priority=priority,
            ttl=self.max_message_ttl,
            hops=0,
            max_hops=self.max_hops
        )
        
        # Add message to sender's queue
        if sender_id in self.nodes:
            self.nodes[sender_id].emergency_messages.append(asdict(message))
        
        # Queue message for relay
        self.message_queue.put(message)
        
        self.logger.info(f"SOS message {message_id} sent from {sender_id}")
        return message_id
    
    def send_location_update(self, 
                           sender_id: str,
                           location: Dict,
                           status: str = "ok") -> str:
        """Send location update through mesh network"""
        
        message_id = str(uuid.uuid4())
        
        message = EmergencyMessage(
            message_id=message_id,
            sender_id=sender_id,
            message_type="location_update",
            content={
                "location": location,
                "status": status,
                "timestamp": datetime.now().isoformat()
            },
            timestamp=datetime.now(),
            priority="medium",
            ttl=1800,  # 30 minutes
            hops=0,
            max_hops=5
        )
        
        # Queue message for relay
        self.message_queue.put(message)
        
        self.logger.debug(f"Location update {message_id} sent from {sender_id}")
        return message_id
    
    def _beacon_service(self):
        """Service to broadcast node presence and discover neighbors"""
        while self.running:
            try:
                current_time = datetime.now()
                
                # Broadcast beacon for each node
                for node_id, node in self.nodes.items():
                    # Skip nodes that haven't been seen recently
                    if (current_time - node.last_seen).seconds > 300:  # 5 minutes
                        continue
                    
                    # Simulate beacon broadcast
                    self._broadcast_beacon(node_id, node)
                
                time.sleep(self.beacon_interval)
                
            except Exception as e:
                self.logger.error(f"Error in beacon service: {e}")
                time.sleep(5)
    
    def _broadcast_beacon(self, node_id: str, node: BeaconNode):
        """Broadcast node beacon to discover neighbors"""
        
        beacon_data = {
            "node_id": node_id,
            "device_type": node.device_type,
            "location": node.location,
            "has_internet": node.has_internet,
            "battery_level": node.battery_level,
            "capabilities": node.capabilities,
            "timestamp": datetime.now().isoformat()
        }
        
        # Simulate beacon discovery by nearby nodes
        for other_id, other_node in self.nodes.items():
            if other_id == node_id:
                continue
            
            # Check if nodes are within range (simplified distance calculation)
            if self._are_nodes_in_range(node, other_node):
                # Add to mesh topology
                self.mesh_topology[node_id].add(other_id)
                self.mesh_topology[other_id].add(node_id)
                
                self.logger.debug(f"Nodes {node_id} and {other_id} discovered each other")
    
    def _are_nodes_in_range(self, node1: BeaconNode, node2: BeaconNode) -> bool:
        """Check if two nodes are within communication range"""
        
        # Simple distance calculation (in real implementation, this would use actual GPS)
        try:
            lat1, lng1 = node1.location.get('lat', 0), node1.location.get('lng', 0)
            lat2, lng2 = node2.location.get('lat', 0), node2.location.get('lng', 0)
            
            # Calculate distance (simplified)
            distance = ((lat1 - lat2) ** 2 + (lng1 - lng2) ** 2) ** 0.5
            
            # Assume 100m range for demo
            return distance < 0.001  # Roughly 100m in degrees
            
        except:
            # If location data is invalid, assume nodes are in range
            return True
    
    def _message_relay_service(self):
        """Service to relay messages through mesh network"""
        while self.running:
            try:
                # Process message queue
                try:
                    message = self.message_queue.get(timeout=1)
                except queue.Empty:
                    continue
                
                # Relay message to connected nodes
                self._relay_message(message)
                
            except Exception as e:
                self.logger.error(f"Error in message relay service: {e}")
                time.sleep(1)
    
    def _relay_message(self, message: EmergencyMessage):
        """Relay message to connected nodes"""
        
        # Check if message has expired
        if (datetime.now() - message.timestamp).seconds > message.ttl:
            self.logger.debug(f"Message {message.message_id} expired")
            return
        
        # Check if message has exceeded max hops
        if message.hops >= message.max_hops:
            self.logger.debug(f"Message {message.message_id} exceeded max hops")
            return
        
        # Find sender node
        if message.sender_id not in self.nodes:
            return
        
        sender_node = self.nodes[message.sender_id]
        
        # Relay to connected nodes
        connected_nodes = self.mesh_topology.get(message.sender_id, set())
        
        for connected_id in connected_nodes:
            if connected_id not in self.nodes:
                continue
            
            connected_node = self.nodes[connected_id]
            
            # Skip if node hasn't been seen recently
            if (datetime.now() - connected_node.last_seen).seconds > 300:
                continue
            
            # Create relayed message
            relayed_message = EmergencyMessage(
                message_id=message.message_id,
                sender_id=message.sender_id,
                message_type=message.message_type,
                content=message.content,
                timestamp=message.timestamp,
                priority=message.priority,
                ttl=message.ttl,
                hops=message.hops + 1,
                max_hops=message.max_hops
            )
            
            # Add to connected node's message queue
            connected_node.emergency_messages.append(asdict(relayed_message))
            
            # If connected node has internet, attempt to send to emergency services
            if connected_node.has_internet and message.message_type == "sos":
                self._send_to_emergency_services(relayed_message, connected_node)
            
            self.logger.debug(f"Relayed message {message.message_id} to {connected_id}")
    
    def _send_to_emergency_services(self, message: EmergencyMessage, node: BeaconNode):
        """Send SOS message to emergency services via internet-connected node"""
        
        try:
            # In real implementation, this would send actual HTTP requests
            # For demo purposes, we'll simulate the process
            
            emergency_payload = {
                "source": "mesh_network",
                "relay_node": node.node_id,
                "original_sender": message.sender_id,
                "message_type": message.message_type,
                "content": message.content,
                "timestamp": message.timestamp.isoformat(),
                "priority": message.priority,
                "hops": message.hops
            }
            
            self.logger.info(f"DEMO: Emergency services would receive: {json.dumps(emergency_payload, indent=2)}")
            
            # Simulate sending to multiple emergency endpoints
            endpoints = [
                "https://api.emergency.gov/sos",
                "https://api.police.gov/emergency",
                "https://api.rescue.gov/alert"
            ]
            
            for endpoint in endpoints:
                self.logger.info(f"DEMO: Sending to {endpoint}")
                # In real implementation:
                # response = requests.post(endpoint, json=emergency_payload, timeout=10)
                # if response.status_code == 200:
                #     self.logger.info(f"Successfully sent to {endpoint}")
            
        except Exception as e:
            self.logger.error(f"Error sending to emergency services: {e}")
    
    def _cleanup_service(self):
        """Service to clean up stale nodes and messages"""
        while self.running:
            try:
                current_time = datetime.now()
                
                # Remove stale nodes
                stale_nodes = []
                for node_id, node in self.nodes.items():
                    if (current_time - node.last_seen).seconds > 1800:  # 30 minutes
                        stale_nodes.append(node_id)
                
                for node_id in stale_nodes:
                    del self.nodes[node_id]
                    if node_id in self.mesh_topology:
                        del self.mesh_topology[node_id]
                    self.logger.info(f"Removed stale node {node_id}")
                
                # Clean up expired messages
                for node in self.nodes.values():
                    node.emergency_messages = [
                        msg for msg in node.emergency_messages
                        if (current_time - datetime.fromisoformat(msg['timestamp'])).seconds < msg['ttl']
                    ]
                
                time.sleep(self.cleanup_interval)
                
            except Exception as e:
                self.logger.error(f"Error in cleanup service: {e}")
                time.sleep(60)
    
    def get_mesh_status(self) -> Dict:
        """Get current mesh network status"""
        
        internet_nodes = [n for n in self.nodes.values() if n.has_internet]
        total_connections = sum(len(connections) for connections in self.mesh_topology.values()) // 2
        
        return {
            "total_nodes": len(self.nodes),
            "internet_nodes": len(internet_nodes),
            "total_connections": total_connections,
            "nodes": [
                {
                    "node_id": node.node_id,
                    "device_type": node.device_type,
                    "location": node.location,
                    "has_internet": node.has_internet,
                    "battery_level": node.battery_level,
                    "last_seen": node.last_seen.isoformat(),
                    "capabilities": node.capabilities,
                    "connected_nodes": list(self.mesh_topology.get(node.node_id, set())),
                    "message_count": len(node.emergency_messages)
                }
                for node in self.nodes.values()
            ],
            "mesh_topology": {
                node_id: list(connections)
                for node_id, connections in self.mesh_topology.items()
            }
        }
    
    def get_node_messages(self, node_id: str) -> List[Dict]:
        """Get messages for a specific node"""
        
        if node_id not in self.nodes:
            return []
        
        return self.nodes[node_id].emergency_messages
    
    def stop_mesh_network(self):
        """Stop the mesh network"""
        self.running = False
        self.logger.info("Smart Beacon Mesh network stopped") 