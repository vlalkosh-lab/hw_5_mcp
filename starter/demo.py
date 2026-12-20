import asyncio
import json

import httpx2
from mcp import Client

MCP_URL = "http://127.0.0.1:8000/mcp"
LM_URL = "http://127.0.0.1:1234/v1/chat/completions"
MODEL = "hw5-clubs"


async def main():
    question = input("Вопрос: ")
    messages = [{"role": "user", "content": question}]

    async with Client(MCP_URL) as client, httpx2.AsyncClient(timeout=120) as http:
        available = await client.list_tools()
        tools = []
        for tool in available.tools:
            function = {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema,
            }
            tools.append({"type": "function", "function": function})

        for _ in range(5):
            response = await http.post(
                LM_URL, json={"model": MODEL, "messages": messages, "tools": tools}
            )
            response.raise_for_status()
            reply = response.json()["choices"][0]["message"]
            if not reply.get("tool_calls"):
                print("Ответ:", reply["content"])
                return

            messages.append(reply)
            for call in reply["tool_calls"]:
                print("Вызов:", json.dumps(call, ensure_ascii=False))
                function = call["function"]
                args = json.loads(function["arguments"])
                result = await client.call_tool(function["name"], args)
                data = result.model_dump_json(by_alias=True, exclude_none=True)
                print("Результат:", data)
                messages.append({"role": "tool", "tool_call_id": call["id"], "content": data})

        print("За пять запросов модель не дала итогового ответа.")


if __name__ == "__main__":
    asyncio.run(main())
