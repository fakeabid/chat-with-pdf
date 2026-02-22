import ollama

response = ollama.chat(
    model="llama3.2",
    messages=[
        {"role": "user", "content": "What is Kerala? Recommend me kerala dishes."}
    ]
)

print(response["message"]["content"])