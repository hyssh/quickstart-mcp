# Quickstart MCP — Model Context Protocol Overview & Demos

An interactive documentation site and working demos to help you understand **Model Context Protocol (MCP)** and explore how it can transform your AI integrations.

## 🎯 What's Inside

| Section | Description |
|---------|-------------|
| **What is MCP?** | Core concepts, how MCP works, and why it exists |
| **Why MCP Matters** | Business value, industry trends, and the case for adoption |
| **Architecture Deep-Dive** | Servers, clients, tools, resources, prompts & transports |
| **Demo: Simple MCP Server** | Build your first MCP server in Python |
| **Demo: Azure OpenAI + MCP** | Connect MCP to Azure OpenAI for real-world AI scenarios |
| **Art of the Possible** | Ideation workshop — patterns, scenarios & brainstorming prompts |

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- [Azure OpenAI](https://learn.microsoft.com/en-us/azure/ai-services/openai/) access (for Demo 2)

### Run the Documentation Site

```bash
# Install doc dependencies
pip install -r requirements.txt

# Serve locally
mkdocs serve
```

Then open [http://localhost:8000](http://localhost:8000) in your browser.

### Run the Demos

```bash
# Install demo dependencies
pip install -r demos/requirements.txt

# Demo 1: Simple MCP Server
cd demos/01-simple-server
python server.py

# Demo 2: Azure OpenAI + MCP (requires Azure credentials)
cd demos/02-azure-mcp
python server.py
```

## 📁 Project Structure

```
quickstart-mcp/
├── docs/                        # MkDocs documentation source
├── demos/                       # Working Python demo code
│   ├── 01-simple-server/        # Minimal MCP server
│   └── 02-azure-mcp/            # Azure OpenAI integration
├── mkdocs.yml                   # MkDocs configuration
└── requirements.txt             # Doc dependencies
```

## 📝 License

This project is for demonstration and educational purposes.
