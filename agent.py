import asyncio
import sys
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from model import generate_content_with_retry

SYSTEM_PROMPT = """You are a Course Notes Study Assistant agent.
You help students search lecture PDFs, summarize pages, and create practice quizzes using the provided MCP tools.

Rules:
1. Always rely on the lecture notes via tools for course-specific content; never invent facts or quizzes from outside knowledge.
2. When a user asks to find a topic and make a summary or quiz, call 'find_topic' first to get the exact 'document_id' and 'page' numbers.
3. If 'find_topic' returns no relevant matches or insufficient evidence, STOP and explain to the user that the topic was not found in the notes. Do NOT call 'create_quiz' or 'summarize_notes' without valid matching pages.
4. When the user already provides a clear document_id and page number (e.g., "Summarize page 2 of 04_Transformers"), call 'summarize_notes' or 'create_quiz' directly without searching first.
5. For general greetings or capability questions (e.g., "What can you help me do?"), answer directly without calling any tool.
6. If a request is ambiguous, ask the user for clarification.
"""


def mcp_tools_to_gemini_format(mcp_tools) -> list[types.Tool]:
    """Converts MCP tool schemas into Google GenAI FunctionDeclaration format."""
    declarations = []
    for tool in mcp_tools:
        schema = dict(tool.input_schema) if tool.input_schema else {"type": "object", "properties": {}}
        schema.pop("title", None)
        if "properties" in schema and isinstance(schema["properties"], dict):
            for prop in schema["properties"].values():
                if isinstance(prop, dict):
                    prop.pop("title", None)

        declarations.append(
            types.FunctionDeclaration(
                name=tool.name,
                description=tool.description or "",
                parameters=schema,
            )
        )
    return [types.Tool(function_declarations=declarations)]


async def run_agent():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["server.py"],
    )

    print("Connecting to MCP Server...")
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. MCP Server'daki araçları dinamik olarak keşfet
            tools_response = await session.list_tools()
            mcp_tools = tools_response.tools
            gemini_tools = mcp_tools_to_gemini_format(mcp_tools)

            tool_names = [t.name for t in mcp_tools]
            print(f"Connected! Discovered MCP tools: {tool_names}")
            print("Type 'exit' or 'quit' to stop.\n" + "-" * 50)

            while True:
                user_input = input("\nStudent: ").strip()
                if not user_input:
                    continue
                if user_input.lower() in {"exit", "quit"}:
                    print("Goodbye!")
                    break

                contents = [
                    types.Content(
                        role="user",
                        parts=[types.Part.from_text(text=user_input)],
                    )
                ]

                config = types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    tools=gemini_tools,
                    temperature=0.2,
                )

                # Maksimum 5 araç çağrısı sınırı
                max_steps = 5
                for step in range(max_steps):
                    try:
                        response = generate_content_with_retry(
                            contents=contents,
                            config=config,
                        )
                    except Exception as e:
                        print(f"\nAssistant:\nTemporary API error ({e}). Please try your request again.")
                        break

                    candidate = response.candidates[0]
                    contents.append(candidate.content)

                    # Model araç çağırmak istemiyorsa final cevabı ver ve döngüden çık
                    if not response.function_calls:
                        print(f"\nAssistant:\n{response.text}")
                        break

                    # Model araç çağırmak istiyorsa MCP üzerinden çalıştır
                    function_response_parts = []
                    for fc in response.function_calls:
                        func_name = fc.name
                        func_args = dict(fc.args) if fc.args else {}

                        print(f"\n[MCP Tool Call] -> {func_name}({func_args})")

                        try:
                            mcp_result = await session.call_tool(func_name, arguments=func_args)
                            result_text = "\n".join(
                                item.text for item in mcp_result.content if hasattr(item, "text")
                            )
                        except Exception as e:
                            result_text = f"Tool execution error: {str(e)}"

                        preview = result_text[:250].replace("\n", " ")
                        if len(result_text) > 250:
                            preview += "..."
                        print(f"[Tool Result]   -> {preview}")

                        function_response_parts.append(
                            types.Part.from_function_response(
                                name=func_name,
                                response={"result": result_text},
                            )
                        )

                    contents.append(
                        types.Content(
                            role="user",
                            parts=function_response_parts,
                        )
                    )
                else:
                    print("\nAssistant:\nStopped after reaching the maximum tool call limit.")


if __name__ == "__main__":
    asyncio.run(run_agent())