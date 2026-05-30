from fastapi import APIRouter
from pydantic import BaseModel
from app.services.voice_assistant import get_voice_questions, create_voice_response
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class VoiceAnswerRequest(BaseModel):
    answer: str

@router.get("/questions")
def voice_questions():
    """Get Nepali voice assessment questions."""
    try:
        return get_voice_questions()
    except Exception as e:
        logger.error(f"Error getting questions: {e}")
        return {"error": str(e), "language": "nepali", "questions": []}

@router.post("/interview")
def voice_interview(request: VoiceAnswerRequest):
    """Process merchant's voice answer and return AI response with audio."""
    try:
        answer_text = request.answer.strip()
        if not answer_text:
            return {"error": "Empty answer", "assistant_text": "कृपया जवाफ दिनुहोस्।", "voice_url": None}
        
        logger.info(f"Processing voice answer: {answer_text[:100]}")
        result = create_voice_response(answer_text)
        return result
        
    except Exception as e:
        logger.error(f"Voice interview error: {e}", exc_info=True)
        return {
            "assistant_text": "मिटाइ हुन सक्दैन। कृपया पुनः प्रयास गर्नुहोस्।",
            "voice_url": None,
            "error": str(e)
        }
