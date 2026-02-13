# Architecture Deep-Dive

## MCP Architecture Overview

MCP follows a **client-server architecture** where AI applications (hosts) communicate with external tools and data through a standardized protocol layer.

```mermaid
graph TB
    subgraph Host ["🖥️ Host Application (e.g., VS Code, Claude Desktop)"]
        LLM["🧠 LLM"]
        MC1["MCP Client 1"]
        MC2["MCP Client 2"]
        LLM <--> MC1
        LLM <--> MC2
    end
    
    subgraph Servers ["MCP Servers"]
        MS1["🔧 MCP Server A<br/>(e.g., GitHub)"]
        MS2["🔧 MCP Server B<br/>(e.g., Database)"]
    end
    
    MC1 <-->|"JSON-RPC 2.0"| MS1
    MC2 <-->|"JSON-RPC 2.0"| MS2
    
    MS1 <--> D1["GitHub API"]
    MS2 <--> D2["PostgreSQL"]
    
    style Host fill:#e3f2fd,color:#000
    style Servers fill:#f3e5f5,color:#000
    style LLM fill:#ff9800,color:#fff
```

---

## Core Components

### 🖥️ Host

The **host application** is the user-facing AI application that manages the overall experience.

- Examples: VS Code + Copilot, Claude Desktop, a custom AI agent
- Manages one or more MCP clients
- Controls which servers to connect to and what permissions to grant

### 🔌 Client

The **MCP client** lives inside the host and maintains a 1:1 connection to an MCP server.

- Sends requests to the server (e.g., "call this tool")
- Receives responses and notifications
- Handles protocol negotiation and capability discovery

### ⚙️ Server

The **MCP server** exposes tools, resources, and prompts to the client.

- Runs as a separate process (locally or remotely)
- Connects to backend systems (APIs, databases, file systems)
- Declares its capabilities during initialization

---

## The Three Primitives

MCP servers expose three types of capabilities:

```mermaid
graph LR
    S["MCP Server"] --> T["🔧 Tools<br/><i>Model-controlled</i>"]
    S --> R["📄 Resources<br/><i>Application-controlled</i>"]
    S --> P["💬 Prompts<br/><i>User-controlled</i>"]
    
    T --> T1["Execute actions"]
    R --> R1["Provide context"]
    P --> P1["Template interactions"]
    
    style S fill:#7c4dff,color:#fff
    style T fill:#4caf50,color:#fff
    style R fill:#2196f3,color:#fff
    style P fill:#ff9800,color:#fff
```

### 🔧 Tools — "What the AI can DO"

Tools are **functions** the LLM can invoke. The model decides when and how to call them.

```json
{
  "name": "query_database",
  "description": "Execute a SQL query against the analytics database",
  "inputSchema": {
    "type": "object",
    "properties": {
      "sql": {
        "type": "string",
        "description": "The SQL query to execute"
      }
    },
    "required": ["sql"]
  }
}
```

!!! info "Key Point"

    Tools are **model-controlled** — the LLM decides to call them based on the user's request. The host application asks for user consent before execution.

---

### 📄 Resources — "What the AI can READ"

Resources provide **data and context** to the model. They're identified by URIs.

```json
{
  "uri": "file:///project/src/main.py",
  "name": "Main application file",
  "mimeType": "text/x-python"
}
```

Resources can be:

- **Static** — Listed by the server (e.g., files in a directory)
- **Dynamic** — Generated on-demand via URI templates (e.g., `db://tables/{table_name}`)

!!! info "Key Point"

    Resources are **application-controlled** — the host decides which resources to attach to the LLM context.

---

### 💬 Prompts — "How the AI should BEHAVE"

Prompts are **reusable templates** that structure LLM interactions for specific tasks.

```json
{
  "name": "code_review",
  "description": "Review code changes with focus on security and performance",
  "arguments": [
    {
      "name": "diff",
      "description": "The code diff to review",
      "required": true
    }
  ]
}
```

!!! info "Key Point"

    Prompts are **user-controlled** — the user explicitly chooses which prompt template to use (like slash commands).

---

## Protocol Flow

Here's what happens when a user asks an AI to use an MCP tool:

```mermaid
sequenceDiagram
    actor User
    participant Host as Host App
    participant Client as MCP Client
    participant Server as MCP Server
    participant Backend as Backend System
    
    User->>Host: "How many open issues in my repo?"
    Host->>Client: Forward to LLM with available tools
    
    Note over Client: LLM decides to call<br/>get_issues tool
    
    Client->>Server: tools/call {name: "get_issues", args: {state: "open"}}
    Server->>Backend: GitHub API request
    Backend-->>Server: API response
    Server-->>Client: Tool result (42 open issues)
    
    Note over Client: LLM formulates<br/>natural language response
    
    Client-->>Host: "There are 42 open issues in your repo."
    Host-->>User: Display response
```

---

## Transport Layer

MCP supports multiple transport mechanisms:

| Transport | Use Case | How It Works |
|-----------|----------|-------------|
| **stdio** | Local servers | Server runs as a child process, communicates via stdin/stdout |
| **HTTP + SSE** | Remote servers | HTTP POST for requests, Server-Sent Events for streaming |
| **Streamable HTTP** | Modern remote | Single HTTP endpoint with optional SSE for streaming |

### stdio (Most Common for Local)

```mermaid
graph LR
    H["Host Process"] <-->|"stdin/stdout"| S["Server Process"]
    style H fill:#4fc3f7,color:#000
    style S fill:#7c4dff,color:#fff
```

- Server is spawned as a child process
- Messages sent via stdin, responses via stdout
- Simple, fast, secure (no network exposure)

### HTTP + SSE (For Remote Servers)

```mermaid
graph LR
    H["Host"] -->|"HTTP POST"| S["Server"]
    S -->|"SSE Stream"| H
    style H fill:#4fc3f7,color:#000
    style S fill:#7c4dff,color:#fff
```

- Client sends requests via HTTP POST
- Server streams responses via Server-Sent Events
- Works across network boundaries

---

## Capability Negotiation

When a client connects to a server, they negotiate capabilities:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as MCP Server
    
    Client->>Server: initialize {capabilities: {...}, clientInfo: {...}}
    Server-->>Client: {capabilities: {tools: {}, resources: {}}, serverInfo: {...}}
    Client->>Server: initialized
    
    Note over Client,Server: Connection ready - client can now<br/>list tools, resources, and prompts
    
    Client->>Server: tools/list
    Server-->>Client: [{name: "query_db", ...}, {name: "get_issues", ...}]
```

This **dynamic discovery** means clients don't need prior knowledge of what a server offers.

---

## Security Model

```mermaid
graph TB
    subgraph Security ["🔒 MCP Security Layers"]
        L1["1. Server declares capabilities"]
        L2["2. Client validates & filters"]
        L3["3. Host enforces policies"]
        L4["4. User grants consent"]
        L1 --> L2 --> L3 --> L4
    end
    
    style Security fill:#fff3e0,color:#000
```

| Layer | Responsibility |
|-------|---------------|
| **Server** | Declares available tools, validates inputs, manages backend auth |
| **Client** | Filters capabilities, enforces rate limits |
| **Host** | Applies security policies, controls server access |
| **User** | Grants or denies consent for tool execution |

!!! warning "Critical Security Principle"

    **The LLM never accesses backend systems directly.** All access goes through the MCP server, which manages its own credentials and enforces access controls.

---

!!! tip "Up Next"

    Now let's see MCP in action! Head to [**Demo: Simple MCP Server**](04-demo-simple-server.md) to build your first MCP server.
