# MCP Client with LangChain + Groq LLM

A Python script that connects a LangChain-powered LLM (via Groq) to multiple **MCP (Model Context Protocol) servers**, letting the LLM discover and call external tools (math, expense tracking, Manim animations) automatically.

## What It Does

1. Spins up an `MultiServerMCPClient` connected to three MCP servers:
   - **math** — a local stdio MCP server run via `uv`/`fastmcp`
   - **expense** — a remote HTTP MCP server (`streamable_http`, with `sse` as a fallback transport)
   - **manim-server** — a local stdio MCP server for generating Manim animations
2. Fetches all available tools from these servers with `client.get_tools()`.
3. Binds those tools to a Groq-hosted LLM (`llama-3.1-8b-instant`) using `llm.bind_tools(tools)`.
4. Sends a sample prompt ("What is the product of 15 and 55") to the LLM.
5. If the LLM responds with a tool call instead of a direct answer, the script:
   - Executes the requested tool via the MCP client
   - Wraps the result in a `ToolMessage`
   - Sends everything back to the LLM to produce a final, human-readable answer

## Flow Diagram

```
User Prompt
     ↓
    LLM
     ↓
Tool call needed?
   ↙       ↘
 NO         YES
  ↓           ↓
Answer    Execute Tool
             ↓
        Tool Result
             ↓
            LLM
             ↓
        Final Answer
```

## Requirements

```bash
pip install langchain-core langchain-openai langchain-mcp-adapters python-dotenv
```

You'll also need:
- `uv` installed (for the math MCP server)
- Python 3.11 with `manim` installed (for the manim-server, macOS path shown)
- A `.env` file with your Groq API key:

```
Grok_Api_key=your_groq_api_key_here
```

## Usage

```bash
python main.py
```

The script will print the discovered tool names, the LLM's tool-call decision, the tool execution result, and the final LLM response.

## Environment Variable Naming

Note the `.env` variable is read as `Grok_Api_key` (mixed case) — despite the name, this is a **Groq** API key (`api.groq.com`), not xAI's Grok.