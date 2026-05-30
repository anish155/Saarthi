import os
import google.generativeai as genai
from elevenlabs.client import ElevenLabs
import logging

logger = logging.getLogger(__name__)

def get_voice_questions():
    """Returns the set of Nepali questions for the frontend to display."""
    return {
        "language": "nepali",
        "questions": [
            {
                "id": 1,
                "question": "तपाईंले आफ्नो व्यवसाय कति समयदेखि चलाउँदै हुनुहुन्छ?",
                "purpose": "Business Stability"
            },
            {
                "id": 2,
                "question": "यदि तपाईंको व्यापारमा अचानक मन्दी आयो भने, तपाईं ऋण कसरी तिर्नुहुन्छ?",
                "purpose": "Risk Management"
            },
            {
                "id": 3,
                "question": "तपाईं आफ्ना सामान आपूर्ति गर्नेहरूलाई (Suppliers) सधैं समयमै पैसा तिर्नुहुन्छ?",
                "purpose": "Reliability"
            }
        ]
    }

def create_voice_response(answer_text: str):
    """
    1. Generates a Nepali reply using Gemini Pro.
    2. Converts reply to speech using ElevenLabs.
    3. Saves the file to /static/response.mp3.
    """
    gen_key = os.getenv("GEMINI_API_KEY")
    el_key = os.getenv("ELEVENLABS_API_KEY")

    try:
        # --- 1. GEMINI TEXT RESPONSE ---
        genai.configure(api_key=gen_key)
        model = genai.GenerativeModel('gemini-pro')
        
        prompt = (
            f"You are Saarthi AI, a helpful financial assistant for Nepali merchants. "
            f"The merchant said: '{answer_text}'. "
            f"Give a 1-sentence encouraging response in simple Nepali. "
            f"Do not use asterisks or bold text."
        )
        
        response = model.generate_content(prompt)
        assistant_text = response.text.strip().replace('*', '')
        logger.info(f"AI Response Text: {assistant_text}")

        # --- 2. ELEVENLABS VOICE SYNTHESIS ---
        audio_url = None
        if el_key:
            client = ElevenLabs(api_key=el_key)
            audio_stream = client.generate(
                text=assistant_text,
                voice="Aria",
                model="eleven_multilingual_v2"
            )
            
            # Ensure static folder exists
            os.makedirs("static", exist_ok=True)
            file_path = os.path.join("static", "response.mp3")
            
            with open(file_path, "wb") as f:
                for chunk in audio_stream:
                    if chunk: f.write(chunk)
            
            # Add a timestamp to bypass browser cache
            audio_url = "/static/response.mp3"
            logger.info("Audio saved successfully to static/response.mp3")

        return {
            "assistant_text": assistant_text,
            "voice_url": audio_url
        }

    except Exception as e:
        logger.error(f"Voice Assistant Error: {e}")
        return {
            "assistant_text": "तपाईंको जवाफको लागि धन्यवाद।", 
            "voice_url": None
        }