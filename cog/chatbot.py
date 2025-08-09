import sqlite3
from transformers import BlenderbotTokenizer, BlenderbotForConditionalGeneration

# Load model and tokenizer
model_name = "facebook/blenderbot-400M-distill"
tokenizer = BlenderbotTokenizer.from_pretrained(model_name)
model = BlenderbotForConditionalGeneration.from_pretrained(model_name)

# Connect to sales database
conn = sqlite3.connect("sales.db")
cursor = conn.cursor()

conversation_history = []
max_length = 128

print("BlenderBot is ready! Type something or 'exit' to quit.\n")

def get_sales_info(customer_name):
    cursor.execute("SELECT customer_id, name FROM customers WHERE name LIKE ?", (f"%{customer_name}%",))
    customer = cursor.fetchone()
    if not customer:
        return f"No sales information found for customer '{customer_name}'."
    customer_id = customer[0]
    cursor.execute("SELECT product, quantity, price, sale_date FROM sales WHERE customer_id=?", (customer_id,))
    sales = cursor.fetchall()
    if not sales:
        return f"No sales records found for customer '{customer_name}'."
    info = f"Sales for {customer[1]}:\n"
    for sale in sales:
        info += f"- {sale[0]}: {sale[1]} units at ${sale[2]} each on {sale[3]}\n"
    return info.strip()

while True:
    user_input = input("You: ")

    if user_input.lower() in ['exit', 'quit', 'bye']:
        print("🤖: Goodbye!")
        break

    # Check for sales info request
    if user_input.lower().startswith("sales info for "):
        customer_name = user_input[15:].strip()
        reply = get_sales_info(customer_name)
        print(f"🤖: {reply}")
        conversation_history.append(user_input)
        conversation_history.append(reply)
        continue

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

conn.close()