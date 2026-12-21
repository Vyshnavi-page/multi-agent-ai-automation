from langgraph.graph import StateGraph, START, END
from typing import TypedDict


class AgentState(TypedDict):
    message: str


def research_agent(state: AgentState):
    print("Research Agent is working...")
    return {"message": "AI Automation helps automate tasks"}


def writer_agent(state: AgentState):
    print("Writer Agent is working...")
    return {"message": "Summary: " + state["message"]}


builder = StateGraph(AgentState)

builder.add_node("researcher", research_agent)
builder.add_node("writer", writer_agent)

builder.add_edge(START, "researcher")
builder.add_edge("researcher", "writer")
builder.add_edge("writer", END)

graph = builder.compile()

result = graph.invoke({"message": ""})

print(result["message"])