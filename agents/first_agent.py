
from langchain_ollama import ChatOllama


class FirstAgent:
    def __init__(self, name):
        self.name = name
        self.llm = ChatOllama(
            model="llama3.2:3b",
            temperature=0
        )

    def work(self, task):
        response = self.llm.invoke(
            f"You are a research agent. Complete this task: {task}"
        )
        return response.content



