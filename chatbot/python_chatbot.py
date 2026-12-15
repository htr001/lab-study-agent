# Chat with an LLM through AILab's API until the user types quit.
import os
from openai import APIError, OpenAI
client = OpenAI(base_url=os.getenv("OPENAI_BASE_URL", "https://ailab.gbu.edu.cn/v1"))
model = os.environ["OPENAI_MODEL"]
messages = [{"role": "system", "content": "You are a patient study coach. Give one hint at a time."}]
print("Ask a question, or type quit.")
while True:
    question = input("\nYou: ").strip()
    if question.lower() == "quit":
        break
    if not question:
        continue
    user_message = {"role": "user", "content": question}
    try:
        response = client.chat.completions.create(
            model=model, messages=messages + [user_message]
        )
        if not getattr(response, "choices", None):
            raise ValueError("Not an API response. Check OPENAI_BASE_URL.")
        answer = response.choices[0].message.content or "(No text returned.)"
        print(f"\nAI: {answer}")
        messages.extend([user_message, {"role": "assistant", "content": answer}])
    except (APIError, ValueError) as error:
        print(f"API error: {error}")