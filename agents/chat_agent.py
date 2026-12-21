
import requests


class ChatAgent:

    def __init__(self, model="llama3.2:3b"):
        self.model = model

    def reply(self, topic, summary, messages):

        system_prompt = f"""
        You are a helpful AI assistant.

        Original Topic:
        {topic}

        Generated Content:
        {summary}

        Instructions:
        1. Remember the original topic.
        2. Understand previous questions and answers.
        3. Answer follow-up questions based on generated content.
        4. You can also use your general knowledge.
        5. Give answers in simple English.
        6. Keep answers clear and useful.
        """

        conversation = [
            {"role": "system", "content": system_prompt}
        ]

        conversation.extend(messages)

        try:
            response = requests.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": self.model,
                    "messages": conversation,
                    "stream": False
                },
                timeout=120
            )

            response.raise_for_status()

            return response.json()["message"]["content"]

        except requests.exceptions.RequestException as e:
            return f"Chat Error: {e}"
