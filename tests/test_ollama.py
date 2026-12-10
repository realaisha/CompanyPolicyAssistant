
import ollama


def test_ollama():

    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=[
            {
                "role": "user",
                "content": "Explain annual leave in one sentence."
            }
        ]
    )

    print("\nOllama response:")
    print(response["message"]["content"])


if __name__ == "__main__":
    test_ollama()
