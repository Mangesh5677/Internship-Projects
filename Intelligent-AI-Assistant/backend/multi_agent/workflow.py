
from typing import TypedDict

from langgraph.graph import StateGraph, START, END


class AgentState(TypedDict):
    question: str
    route: str
    answer: str


class MultiAgentWorkflow:

    def __init__(self, client, rag_service, ai_agent):

        self.client = client
        self.rag_service = rag_service
        self.ai_agent = ai_agent

        workflow = StateGraph(AgentState)

        # Register agents
        workflow.add_node("supervisor", self.supervisor_agent)
        workflow.add_node("research", self.research_agent)
        workflow.add_node("tools", self.tool_agent)
        workflow.add_node("general", self.general_agent)

        # Starting point
        workflow.add_edge(START, "supervisor")

        # Supervisor chooses an agent
        workflow.add_conditional_edges(
            "supervisor",
            self.select_agent,
            {
                "research": "research",
                "tools": "tools",
                "general": "general"
            }
        )

        # All agents return to the user
        workflow.add_edge("research", END)
        workflow.add_edge("tools", END)
        workflow.add_edge("general", END)

        self.app = workflow.compile()

    # Supervisor Agent
    def supervisor_agent(self, state: AgentState):

        question = state["question"].lower()

        calculation_words = [
            "calculate", "multiply", "addition",
            "subtract", "divide", "square",
            "percentage"
        ]

        research_words = [
            "pdf", "document", "uploaded",
            "according to", "in the document",
            "from my file"
        ]

        if any(word in question for word in calculation_words):
            route = "tools"

        elif any(word in question for word in research_words):
            route = "research"

        else:
            route = "general"

        return {"route": route}

    # Routing function
    def select_agent(self, state: AgentState):

        return state["route"]

    # Research Agent
    def research_agent(self, state: AgentState):

        context = self.rag_service.ask_question(
            state["question"]
        )

        if context == "No relevant documents found.":
            return {
                "answer": "No relevant uploaded documents were found."
            }

        response = self.client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Answer using only the supplied document context. "
                        "If the answer is missing, say so. "
                        "Do not invent facts."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"Context:\n{context}\n\n"
                        f"Question: {state['question']}"
                    )
                }
            ]
        )

        return {
            "answer": response.choices[0].message.content
        }

    # Tool Execution Agent
    def tool_agent(self, state: AgentState):

        answer = self.ai_agent.run(state["question"])

        return {"answer": answer}

    # General AI Agent
    def general_agent(self, state: AgentState):

        response = self.client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful AI assistant."
                },
                {
                    "role": "user",
                    "content": state["question"]
                }
            ]
        )

        return {
            "answer": response.choices[0].message.content
        }

    # Execute workflow
    def run(self, question: str):

        result = self.app.invoke({
            "question": question,
            "route": "",
            "answer": ""
        })

        return result
