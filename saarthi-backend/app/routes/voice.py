from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from app.database import get_db
from app.routes.merchants import MerchantDB, MerchantPsychometricDB
from app.services.voice_assistant import get_voice_questions, create_voice_response
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class VoiceAnswerRequest(BaseModel):
    answer: str
    language: str = "nepali"
    merchant_id: Optional[str] = None
    session_id: Optional[str] = None


def _save_completed_interview(result: dict, db: Session) -> bool:
    merchant_id = result.get("merchant_id")
    answers = result.pop("_session_answers", [])
    if not merchant_id or not result.get("completed"):
        return False

    merchant = db.query(MerchantDB).filter(MerchantDB.id == merchant_id).first()
    if not merchant:
        return False

    score = float(result.get("interview_score") or 0.0)
    merchant.trust_score = score
    merchant.voice_interview_score = score
    merchant.voice_interview_completed = True
    merchant.psychometric_traits = result.get("psychometric_traits") or {}
    merchant.score_updated_at = datetime.utcnow()

    session_id = result.get("session_id") or "voice"
    for index, answer in enumerate(answers, start=1):
        question_id = f"VOICE-{session_id}-{index}"
        exists = db.query(MerchantPsychometricDB).filter(
            MerchantPsychometricDB.merchant_id == merchant_id,
            MerchantPsychometricDB.question_id == question_id,
        ).first()
        if exists:
            continue

        db.add(MerchantPsychometricDB(
            merchant_id=merchant_id,
            question_id=question_id,
            trait=answer.get("trait") or "voice",
            answer=answer.get("answer") or "",
            question=answer.get("question"),
            score=float(answer.get("score") or 0.0),
            reason=answer.get("reason"),
        ))

    db.commit()
    return True

@router.get("/questions")
def voice_questions():
    """Get Nepali voice assessment questions."""
    try:
        return get_voice_questions()
    except Exception as e:
        logger.error(f"Error getting questions: {e}")
        return {"error": str(e), "language": "nepali", "questions": []}

@router.post("/interview")
def voice_interview(request: VoiceAnswerRequest, db: Session = Depends(get_db)):
    """Process merchant's voice answer and return AI response with audio."""
    try:
        answer_text = request.answer.strip()
        if not answer_text:
            assistant_text = "Please say your answer." if request.language == "english" else "कृपया जवाफ दिनुहोस्।"
            return {"error": "Empty answer", "assistant_text": assistant_text, "voice_url": None, "language": request.language}
        
        logger.info(f"Processing voice answer: {answer_text[:100]}")
        result = create_voice_response(
            answer_text=answer_text,
            language=request.language,
            merchant_id=request.merchant_id,
            session_id=request.session_id,
        )
        result["saved_to_database"] = _save_completed_interview(result, db)
        return result
        
    except Exception as e:
        logger.error(f"Voice interview error: {e}", exc_info=True)
        return {
            "assistant_text": "Sorry, please try again." if getattr(request, "language", "") == "english" else "माफ गर्नुहोस्, कृपया पुनः प्रयास गर्नुहोस्।",
            "voice_url": None,
            "language": getattr(request, "language", "nepali"),
            "error": str(e)
        }
