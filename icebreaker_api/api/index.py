from flask import Flask, request, jsonify
from openai import OpenAI
import os

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():
    # 1. BROWSER TEST
    if request.method == 'GET':
        key_status = "Found" if os.environ.get("OPENAI_API_KEY") else "MISSING"
        return jsonify({
            "status": "Online",
            "service": "Ultimate Icebreaker & Opener AI",
            "message": "Send a bio and a goal (Dating/Sales) to get perfect openers.",
            "api_key_check": key_status
        })

    # 2. THE REAL TOOL
    try:
        my_api_key = os.environ.get("OPENAI_API_KEY")
        if not my_api_key:
            return jsonify({"error": "Configuration Error: OPENAI_API_KEY is missing"}), 500

        client = OpenAI(api_key=my_api_key)
        data = request.get_json()
        
        if not data or 'bio' not in data:
            return jsonify({"error": "Please send JSON with a 'bio' field"}), 400
        
        # Inputs
        bio_text = data['bio']
        # Default to "Dating" if they don't specify, but allow "Sales", "Networking", "Recruiting"
        goal = data.get('goal', 'Dating') 
        
        # === THE CHARISMA PROMPT ===
        prompt = f"""
        Act as a World-Class Copywriter and Charisma Coach.
        
        Task: Analyze the following profile/bio and generate 3 hyper-personalized opening lines (Icebreakers).
        
        Context/Goal: {goal}
        Profile Text: "{bio_text}"
        
        Return ONLY valid JSON with this structure:
        {{
            "profile_analysis": "Identify 2-3 hooks (interests/pain points) found in the bio",
            "openers": [
                {{
                    "style": "Witty / Humorous",
                    "text": "The actual message to send...",
                    "why_it_works": "Brief explanation of the psychology"
                }},
                {{
                    "style": "Complimentary / Warm",
                    "text": "The actual message to send...",
                    "why_it_works": "Brief explanation"
                }},
                {{
                    "style": "Bold / Pattern Interrupt",
                    "text": "The actual message to send...",
                    "why_it_works": "Brief explanation"
                }}
            ]
        }}
        """
        # ===========================

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert conversationalist. Output only raw JSON."},
                {"role": "user", "content": prompt}
            ]
        )
        
        return jsonify({"cleaned_data": response.choices[0].message.content})

    except Exception as e:
        return jsonify({"error": f"Processing Failed: {str(e)}"}), 500

if __name__ == '__main__':
    app.run()