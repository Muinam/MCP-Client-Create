from langchain_core.tools import retriever
from asyncio import coroutines
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.messages import ToolMessage
import os 

load_dotenv()

SERVER = {
    "math":{
        "transport": "stdio",
        "command": r"C:\Users\SABRI LAPTOP\.local\bin\uv.exe",
        "args": [
            "run", 
            "fastmcp", 
            "run",
            r"E:\Mcp Client\main.py"
            ]
    },
    
    "expense": {
        "transport": "streamable_http",  # if this fails, try "sse"
        "url": "https://splendid-gold-dingo.fastmcp.app/mcp"
    },

    "manim-server": {
        "transport": "stdio",
        "command": "/Library/Frameworks/Python.framework/Versions/3.11/bin/python3",
        "args": [
        "/Users/nitish/desktop/manim-mcp-server/src/manim_server.py"
      ],
        "env": {
        "MANIM_EXECUTABLE": "/Library/Frameworks/Python.framework/Versions/3.11/bin/manim"
      }
    }
}


async def main():
    # MCP Client create kar rahe hain aur SERVER configuration pass kar rahe hain
    client = MultiServerMCPClient(SERVER)

    # MCP Server se available tools ko retrieve kar rahe hain
    # await is liye kyun ke get_tools() ek async operation hai
    tools = await client.get_tools()
    
    # Tools ko name ke through easily access karne ke liye empty dictionary bana rahe hain
    named_tools = {}
    for tool in tools:
        # Tool ka name dictionary ki key aur tool object ko value bana rahe hain
        # Is se baad mein tool ko name se directly access kar sakte hain
        named_tools[tool.name] = tool

    print(named_tools.key())

    # LLM Creation with Model and API Key
    llm = ChatOpenAI(
        model="llama-3.1-8b-instant",
        api_key=os.getenv("Grok_Api_key"),
        base_url="https://api.groq.com/openai/v1"
    )
     # LLM ko MCP ke tools ke saath bind kar rahe hain
    # Ab LLM zaroorat parne par available tools ko call kar sakta hai
    llm_with_tool = llm.bind_tools(tools)
    
    # User Prompt
    prompt = "What is the product of 15 and 55"

    # Pehli dafa prompt LLM ko send kar rahe hain
    # ainvoke() async version hai, is liye await use kar rahe hain
    response = await llm_with_tool.ainvoke(prompt)
    
    # Check kar rahe hain ke LLM ne koi tool call request ki hai ya nahi
    # Agar tool_calls nahi hain to LLM ne direct answer diya hai
    if not getattr(response, "tool_calls",None):
        print("\nLLm Reply:", response.content)
        return

    # Tool Calls ka result store karne ke liye list bana rahe hain
    tool_message = []

   # LLM ne jitne tools call karne ko kaha hai un par loop chala rahe hain
    for tc in response.tool_calls:
        # LLM ke tool call se tool ka name nikal rahe hain
        Selected_tool = tc['name']
        # Tool ko jo arguments/inputs dene hain woh nikal rahe hain
        Selected_tool_args = tc['args']
        # Tool call ki unique ID nikal rahe hain
        # Ye ID baad mein ToolMessage mein use hogi
        Selected_tool_id = tc['id']

        # Tool ko actual mein execute kar rahe hain
        # named_tools dictionary se selected tool ko name ke through access kar rahe hain
        result = await named_tools[Selected_tool].ainvoke(Selected_tool_args)
        print("Tool Result: ", result)

        # Tool ke result ko ToolMessage mein convert kar rahe hain
        # Ye message LLM ko batayega ke tool ne kya result return kiya
        tool_message = ToolMessage(
            content=result,
            tool_call_id=Selected_tool_id
        )

     # Tool ka result LLM ko dobara send kar rahe hain
    # Ab LLM tool result ko samajh kar final human-readable answer dega
    final_response = await llm_with_tool.ainvoke([prompt, response, tool_message])
    print("Final Response: ", final_response.content)

if __name__ == "__main__":
    asyncio.run(main())

# User Prompt
#      ↓
# LLM
#      ↓
# Tool call hai?
#    ↙       ↘
#  NO         YES
#  ↓           ↓
# Answer    Tool Execute
#              ↓
#         Tool Result
#              ↓
#            LLM
#              ↓
#         Final Answer