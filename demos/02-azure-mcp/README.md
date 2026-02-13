# Demo 2: Azure OpenAI + MCP

Azure OpenAI using MCP tools for function calling.

## Setup

```bash
pip install -r ../requirements.txt

# Configure Azure credentials
cp .env.example .env
# Edit .env with your Azure OpenAI details

# Login to Azure
az login
```

## Run

```bash
python client.py
```
