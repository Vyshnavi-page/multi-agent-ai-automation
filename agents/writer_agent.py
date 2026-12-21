
from langchain_ollama import ChatOllama


class WriterAgent:

    def __init__(self):
        self.llm = ChatOllama(
            model="llama3.2:3b",
            temperature=0
        )

    def write(self, information):
        prompt = f"""
        You are a professional writing agent.
        Write a clear and simple summary of this information:

        {information}
        """

        response = self.llm.invoke(prompt)
        return response.content



