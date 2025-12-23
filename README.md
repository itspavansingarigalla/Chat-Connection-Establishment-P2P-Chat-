# TASK 2: Peer-to-Peer (P2P) Chat Application

## Overview
This project implements a **Peer-to-Peer (P2P) Chat System** where users first register with a central server and then communicate directly with each other without relying on the server for message relay. The system combines centralized user management with decentralized peer-to-peer communication.

## Project Objective
- Implement a hybrid architecture with central server for user registration and P2P direct communication
- Enable real-time bidirectional chat between two users
- Demonstrate multi-threaded server implementation
- Implement dynamic port allocation for P2P connections
- Handle user registration, lookup, and session management

## Features
✅ **User Registration**: Users register with server using unique username  
✅ **User Discovery**: Server maintains and provides list of connected users  
✅ **P2P Communication**: Direct socket connection between peers (no server relay)  
✅ **Dynamic Port Assignment**: Each client gets unique port for incoming P2P connections  
✅ **Listener Thread**: Each client runs background listener for incoming chat requests  
✅ **Alternating Chat**: Conversation alternates between send and receive  
✅ **Session Termination**: Type `EOM` (End of Message) to end chat session  
✅ **Multi-user Support**: Multiple users can register and chat simultaneously  

## System Architecture

### Two-Tier Architecture
```
┌──────────────┐         ┌──────────────┐         ┌──────────────┐
│   Client A   │         │   Server     │         │   Client B   │
│              │◄───────▶│              │◄───────▶│              │
│ (Register)   │ TCP     │ (User List)  │ TCP     │ (Register)   │
└──────────────┘         └──────────────┘         └──────────────┘
       │                                                  │
       └──────────────────────────────────────────────────┘
            P2P Direct Chat (No Server Involvement)
```

## How It Works

### Phase 1: Server Setup
1. **Server starts** and listens on port 12349 for client registrations
2. Server maintains a list of all connected users with their IPs and ports
3. Server handles `list` and `exit` commands from clients

### Phase 2: Client Registration
1. **Client starts** and connects to server at `127.0.0.1:12349`
2. Client provides unique username
3. Client starts **listener thread** on dynamic port for incoming P2P requests
4. Client registers with server: `{username, ip_address, listener_port}`

### Phase 3: User Discovery
1. Client can request `list` command to get all registered users
2. Server returns list of online users with their connection details

### Phase 4: P2P Chat Initiation
1. **Initiator client** requests username of target user
2. Server looks up target user's IP and port
3. **Initiator** connects directly to target's listener port
4. Direct socket connection established between peers

### Phase 5: Alternating Chat
1. **Initiator sends first message**
2. **Listener receives and sends response**
3. **Pattern continues** alternately
4. Either user types `EOM` to end chat session

### Phase 6: Termination
1. User types `exit` to disconnect from server
2. Server removes user from list
3. All P2P connections are closed

## File Structure
```
TASK 2/
├── c2.py               # Client application with P2P chat
├── s2.py               # Server application (user registration & management)
├── T2readme.txt        # Original task description
├── TASK_2.pcap         # Network traffic capture file
└── README.md           # This file
```

## Technical Details

### Server Architecture (`s2.py`)
**Port**: 12349  
**Function**: User registration and session management

**Commands Supported**:
- Registration: `{username}:{ip}:{port}`
- `list`: Return all connected users
- `exit`: Remove user and close connection

**Server Data Structure**:
```python
connected_users = {
    'username1': {'ip': '127.0.0.1', 'port': 54321},
    'username2': {'ip': '127.0.0.1', 'port': 54322},
}
```

### Client Architecture (`c2.py`)
**Functions**:
1. **Main Thread**: User interaction and server communication
2. **Listener Thread**: Accept incoming P2P chat requests
3. **Chat Thread**: Manage P2P message exchange

**Dynamic Port Assignment**:
- Each client gets unique port (OS assigns automatically)
- Client registers this port with server
- Other clients use this port to initiate chat

## Installation & Setup

### Prerequisites
- **Python 3.x** installed on your system
- Both client and server files in accessible location
- Terminal/command prompt access

### Installation Steps
1. Download both `c2.py` and `s2.py`
2. Place in same directory (or adjust paths as needed)
3. No external dependencies required (uses only Python standard library)

## How to Run

### Step 1: Start the Server
Open a terminal and run:
```bash
python s2.py
```
Expected output:
```
[Server] Starting server on 127.0.0.1:12349...
[Server] Listening for connections...
[Server] User registered: user1 from 127.0.0.1:54321
[Server] User registered: user2 from 127.0.0.1:54322
```

### Step 2: Start First Client (Terminal 2)
```bash
python c2.py
```
Expected output:
```
Enter your username: alice
Registered with server. Your port: 54321
Commands: list / chat / exit
```

### Step 3: Start Second Client (Terminal 3)
```bash
python c2.py
```
Expected output:
```
Enter your username: bob
Registered with server. Your port: 54322
Commands: list / chat / exit
```

### Step 4: View Connected Users
In either client, type `list`:
```
Commands: list / chat / exit
list
Connected users:
1. alice (127.0.0.1:54321)
2. bob (127.0.0.1:54322)
```

### Step 5: Initiate P2P Chat
In client 1 (alice), type `chat`:
```
Commands: list / chat / exit
chat
Enter username to chat with: bob
Connecting to bob...
Connected! Type 'EOM' to end chat.

[Send]: Hello Bob!
[Received]: Hi Alice!
[Send]: How are you?
[Received]: I'm doing great!
[Send]: EOM
[Chat ended by you]
```

### Step 6: Terminate Connection
Type `exit` to disconnect:
```
Commands: list / chat / exit
exit
Disconnecting from server...
Connection closed.
```

## Example Scenario

### Complete Workflow
```
Terminal 1 (Server):
$ python s2.py
[Server] Server listening on 127.0.0.1:12349

Terminal 2 (Alice):
$ python c2.py
Enter your username: alice
Your listener port: 54321
Commands: list / chat / exit

Terminal 3 (Bob):
$ python c2.py
Enter your username: bob
Your listener port: 54322
Commands: list / chat / exit

Alice:
list
Users: alice (54321), bob (54322)

Alice:
chat
Enter username: bob
Connected!
[Send]: Hi Bob!

Bob (listener accepted connection):
[Received]: Hi Bob!
[Send]: Hey Alice!

Alice:
[Received]: Hey Alice!
[Send]: EOM
Chat ended.
```

## Message Format

### Server Registration
```
Format: username:ip:listener_port
Example: alice:127.0.0.1:54321
```

### P2P Chat Messages
```
Format: Plain text (alternating send/receive)
Terminator: EOM (case-insensitive)
Max Size: 1024 bytes per message
```

## Network Communication

### Server Communication (TCP)
- **Server Port**: 12349
- **Client to Server**: Registration, list request, exit command
- **Communication Type**: Synchronous request-response

### P2P Communication (TCP)
- **Initiator→Listener**: Dynamic ports (OS assigned)
- **Connection Type**: Direct socket connection
- **Message Exchange**: Alternating bidirectional

### Network Flow
```
1. Client registers with Server (Port 12349)
2. Client starts Listener (Dynamic Port)
3. Initiator connects to Listener (Dynamic Port)
4. Direct P2P Communication (No Server Involvement)
5. Users disconnect / Chat ends
```

## Advantages of P2P Architecture
✅ **Reduced Server Load**: Server only handles registration, not message relay  
✅ **Privacy**: Messages don't pass through central server  
✅ **Scalability**: Server doesn't become bottleneck for chat traffic  
✅ **Low Latency**: Direct connections between peers  
✅ **Flexibility**: Peers can communicate using various protocols  

## Concurrency Handling

### Multi-threading
- **Server**: Handles multiple clients with thread per client
- **Client**: Main thread + listener thread for concurrent operations
- **Thread-safe**: Uses locks where needed for shared resources

## Error Handling
- Invalid username: Handled and rejected
- User not found: Returns appropriate message
- Connection loss: Graceful cleanup
- Port conflicts: OS handles with dynamic assignment
- Timeout: Configurable socket timeout

## Troubleshooting

### Issue: Server port already in use
**Solution**: `Address already in use` - wait 30 seconds or use different port

### Issue: Client can't connect to server
**Solution**: Ensure server is running on `127.0.0.1:12349`

### Issue: User not found in list
**Solution**: Ensure target user is connected and registered

### Issue: P2P connection fails
**Solution**: Check both clients' listener ports are correct

### Issue: Message not received
**Solution**: Verify both clients are in alternating chat mode

## Learning Outcomes
- Hybrid centralized-decentralized architecture design
- Multi-threaded server implementation
- Dynamic port allocation and management
- Socket programming for both server and P2P connections
- Concurrent client handling
- Thread synchronization and safety
- Network protocol design

## PCAP File Analysis
`TASK_2.pcap` contains:
- Client registration messages
- Server list responses
- P2P connection establishment
- Chat message exchange
- Session termination

## Author
**CS24MTECH11006**

## Course
Network Protocols & Programming (TASK 2)

## License
This project is created for educational purposes.

## References
- [Python Socket Programming](https://docs.python.org/3/library/socket.html)
- [Threading in Python](https://docs.python.org/3/library/threading.html)
- [P2P Architecture](https://en.wikipedia.org/wiki/Peer-to-peer)
- [TCP Protocol](https://en.wikipedia.org/wiki/Transmission_Control_Protocol)
