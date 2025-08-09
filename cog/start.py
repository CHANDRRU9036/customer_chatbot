from transformers import BlenderbotTokenizer, BlenderbotForConditionalGeneration

# Load model and tokenizer
model_name = "facebook/blenderbot-400M-distill"
tokenizer = BlenderbotTokenizer.from_pretrained(model_name)
model = BlenderbotForConditionalGeneration.from_pretrained(model_name)

conversation_history = []
max_length = 128

print("BlenderBot is ready! Type something or 'exit' to quit.\n")

while True:
    # Take user input
    user_input = input("You: ")

    if user_input.lower() in ['exit', 'quit', 'bye']:
        print("🤖: Goodbye!")
        break

    # Format conversation history
    formatted_history = ""
    for i, turn in enumerate(conversation_history):
        speaker = "user" if i % 2 == 0 else "bot"
        formatted_history += f"{speaker}: {turn}\n"
    formatted_history += f"user: {user_input}"

    # Tokenize and truncate if needed
    inputs = tokenizer([formatted_history], return_tensors="pt", truncation=True, max_length=max_length)

    # Generate bot response
    reply_ids = model.generate(
        **inputs,
        max_length=max_length,
        num_beams=5,
        no_repeat_ngram_size=3,
        repetition_penalty=1.5,
        early_stopping=True
    )

    reply = tokenizer.decode(reply_ids[0], skip_special_tokens=True).strip()
    print(f"🤖: {reply}")

    # Add to history
    conversation_history.append(user_input)
    conversation_history.append(reply)
