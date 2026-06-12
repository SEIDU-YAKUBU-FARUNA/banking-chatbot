

# chatbot.py
# Here is the magic: importing our database functions from our separate file!
from database import init_db, save_scam_report

SCAM_INDICATORS = {
    "otp": 4,
    "pin": 4,
    "password": 4,
    "urgent": 3,
    "transfer money": 3,
    "verify account": 2,
    "click link": 3,
    "suspended": 2
}

BANKING_RESPONSES = {
    "hello": "Welcome to ABC Bank! How can I assist you today? 😊",
    "reset pin": "To reset your PIN, please open our mobile app, go to Settings > Security > Reset PIN. Never share your PIN with anyone!",
    "block card": "If your card is lost or stolen, you can block it instantly via our mobile app under 'Card Management' or call our emergency line immediately."
}

def calculate_scam_risk(user_input: str) -> tuple[int, str]:
    """
    Analyzes the text, calculates a fraud risk score, and determines risk level.
    """
    score = 0
    cleaned_text = user_input.lower()
    
    for keyword, points in SCAM_INDICATORS.items():
        if keyword in cleaned_text:
            score += points
            
    if score >= 6:
        risk_level = "High Risk"
    elif 3 <= score < 6:
        risk_level = "Medium Risk"
    else:
        risk_level = "Low Risk"
        
    return score, risk_level

def process_message(user_input: str) -> str:
    """
    Processes plain text FAQ requests.
    """
    cleaned_input = user_input.strip().lower()
    if cleaned_input in BANKING_RESPONSES:
        return BANKING_RESPONSES[cleaned_input]
    return "Bot: I didn't quite understand that. Type 'report' to flag a scam, or ask about 'reset pin' or 'block card'."

def main():
    # Call the initialization function imported from database.py
    init_db()
    
    print("=============================================")
    print("  ABC BANK SECURITY & AI ASSISTANT ONLINE     ")
    print("=============================================")
    print("Options: Type your question, type 'report' to flag a scam, or 'exit' to quit.\n")
    
    while True:
        user_query = input("You: ").strip()
        
        if user_query.lower() == "exit":
            print("Bot: Thank you for choosing ABC Bank. Stay safe! 👋")
            break
            
        if not user_query:
            continue
            
        # SCAM REPORTING WORKFLOW
        if user_query.lower() == "report":
            print("\nBot: [Scam Reporting Mode] Please enter the phone number or sender ID of the suspect:")
            suspect_number = input("You (Number): ").strip()
            
            print("Bot: Please paste the exact message or describe the suspicious call details:")
            scam_message = input("You (Message): ").strip()
            
            score, risk_level = calculate_scam_risk(scam_message)
            
            # Using the function imported from database.py to save data
            save_scam_report(suspect_number, scam_message, score, risk_level)
            
            print(f"\n🟢 Bot: Report submitted successfully! [Saved via database.py]")
            print(f"Analysis -> Risk Score: {score} | Risk Level: {risk_level}\n")
            continue
            
        reply = process_message(user_query)
        print(f"\n{reply}\n")

if __name__ == "__main__":
    main()


