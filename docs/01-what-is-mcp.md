# What is MCP?

## The Problem: AI Integration is Fragmented

Today, every AI application builds its own custom integrations. Want your LLM to search files? Write a custom integration. Query a database? Another custom integration. Each tool, each data source — a bespoke connection.

```mermaid
graph LR
    A[AI App 1] -->|Custom Code| D[Tool A]
    A -->|Custom Code| E[Tool B]
    B[AI App 2] -->|Custom Code| D
    B -->|Custom Code| F[Tool C]
    C[AI App 3] -->|Custom Code| E
    C -->|Custom Code| F
    style A fill:#ff6b6b,color:#fff
    style B fill:#ff6b6b,color:#fff
    style C fill:#ff6b6b,color:#fff
```

This is the **M×N problem** — M applications × N tools = M×N custom integrations. It doesn't scale.

---

## The Solution: A Universal Protocol

**Model Context Protocol (MCP)** is an open standard that provides a universal way for AI applications to connect to external data sources and tools.

Think of it like **USB for AI** — before USB, every device needed its own proprietary cable. MCP does the same thing for AI integrations.

```mermaid
graph LR
    A[AI App 1] -->|MCP| G[MCP Protocol]
    B[AI App 2] -->|MCP| G
    C[AI App 3] -->|MCP| G
    G -->|MCP| D[Tool A]
    G -->|MCP| E[Tool B]
    G -->|MCP| F[Tool C]
    style G fill:#7c4dff,color:#fff
    style A fill:#4fc3f7,color:#000
    style B fill:#4fc3f7,color:#000
    style C fill:#4fc3f7,color:#000
```

!!! info "Key Insight"

    MCP turns the **M×N problem** into an **M+N solution**. Build one MCP server for your tool, and every MCP-compatible AI application can use it.

---

## MCP at a Glance

| Aspect | Details |
|--------|---------|
| **Created by** | Anthropic (open-sourced Nov 2024) |
| **Protocol type** | JSON-RPC 2.0 based |
| **Transport** | stdio, HTTP+SSE, Streamable HTTP |
| **Language SDKs** | Python, TypeScript, Java, C#, Go, and more |
| **Adopted by** | GitHub Copilot, Cursor, Windsurf, Claude Desktop, and many others |

---

## What MCP is NOT

!!! warning "Common Misconceptions"

    - ❌ **Not an AI model** — MCP doesn't do inference; it connects models to tools
    - ❌ **Not an API gateway** — It's a protocol for AI-specific interactions (tools, resources, prompts)
    - ❌ **Not vendor-locked** — Open standard, works with any LLM provider
    - ❌ **Not just for chat** — Works with agents, coding assistants, data pipelines, and more

---

## How Does It Compare?

| Feature | REST APIs | LLM Plugins (e.g., ChatGPT) | **MCP** |
|---------|-----------|------|---------|
| Standardized | ❌ Each API is different | ⚠️ Vendor-specific | ✅ Universal protocol |
| AI-native | ❌ Designed for apps | ⚠️ Limited to chat | ✅ Tools, resources, prompts |
| Bidirectional | ❌ Request/response | ❌ Request/response | ✅ Server can notify client |
| Discovery | ❌ Read docs manually | ⚠️ Plugin manifest | ✅ Dynamic capability discovery |
| Open standard | ✅ HTTP is open | ❌ Proprietary | ✅ Open specification |

---

## The Three Pillars of MCP

MCP servers can expose three types of capabilities:

=== "🔧 Tools"

    **Actions the AI can take.** Think of these as functions the LLM can call.
    
    - Query a database
    - Create a GitHub issue
    - Send an email
    - Run a calculation

=== "📄 Resources"

    **Data the AI can read.** Structured or unstructured content provided to the model.
    
    - File contents
    - Database records
    - API responses
    - Configuration data

=== "💬 Prompts"

    **Reusable prompt templates.** Pre-built instructions that guide the AI's behavior.
    
    - "Summarize this codebase"
    - "Generate a SQL query for..."
    - "Review this PR with focus on..."

---

!!! tip "Up Next"

    Now that you understand what MCP is, let's explore [**why it matters**](02-why-mcp-matters.md) for your organization.
