
import json
from groq import Groq

from tools.calculator import calculate


class AIAgent:

    def __init__(self, client):
        self.client = client

    def run(self, question):

        tools = [
            {
                "type": "function",
                "function": {
                    "name": "calculate",
                    "description": "Calculate mathematical expressions.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "expression": {
                                "type": "string",
                                "description": "Math expression, such as 25 * 12"
                            }
                        },
                        "required": ["expression"]
                    }
                }
            }
        ]

        messages = [
            {
                "role": "system",
                "content": "You are a helpful AI agent. Use the calculator tool for mathematical calculations."
            },
            {
                "role": "user",
                "content": question
            }
        ]

        response = self.client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        if assistant_message.tool_calls:

            messages.append(assistant_message)

            for tool_call in assistant_message.tool_calls:

                function_name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments)

                if function_name == "calculate":
                    result = calculate(arguments["expression"])
                else:
                    result = "Unknown tool"

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })

            final_response = self.client.chat.completions.create(
                model="qwen/qwen3.8-27b",
                messages=messages
            )

            return final_response.choices[0].message.content

        return assistant_message.content
