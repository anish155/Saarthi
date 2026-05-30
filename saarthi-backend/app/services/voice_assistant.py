import json
import logging
import os
import re
from base64 import b64encode
from uuid import uuid4

from elevenlabs.client import ElevenLabs
from google import genai
from google.genai import types

from app.data.sample_data import PSYCHOMETRIC_RESPONSES
from app.utils.helpers import clamp

logger = logging.getLogger(__name__)

DEFAULT_ELEVENLABS_VOICE_ID = "9BWtsMINqrJLrRacOk9x"  # Aria
VOICE_INTERVIEW_SESSIONS = {}

TRAIT_SEQUENCE = [
    {
        "trait": "conscientiousness",
        "focus": "payment discipline, reliability, and follow-through",
    },
    {
        "trait": "risk_aversion",
        "focus": "how the merchant handles slow sales, debt pressure, and shocks",
    },
    {
        "trait": "honesty",
        "focus": "truthfulness, records, transparent reporting, and proof",
    },
    {
        "trait": "diligence",
        "focus": "daily routines, stock tracking, savings, and business discipline",
    },
]


def get_voice_questions():
    """Returns a lightweight description of the adaptive interview."""
    return {
        "language": "nepali",
        "questions": [
            {
                "id": 1,
                "question": "Say Namaste, then tell Saarthi your occupation or business type.",
                "purpose": "Occupation Discovery",
            },
            {
                "id": 2,
                "question": "Saarthi will ask follow-up questions based on that occupation.",
                "purpose": "Adaptive Trust Interview",
            },
            {
                "id": 3,
                "question": "Answers are scored as psychometric trust signals for the merchant.",
                "purpose": "Merchant Scoring",
            },
        ],
    }


def _is_english(language: str) -> bool:
    return language == "english"


def _is_greeting(answer_text: str) -> bool:
    text = answer_text.strip().lower()
    greetings = ["namaste", "namaskar", "hello", "hi", "hey", "नमस्ते", "नमस्कार"]
    return any(greeting in text for greeting in greetings) and len(text.split()) <= 4


def _new_session(merchant_id: str | None, language: str) -> dict:
    session_id = uuid4().hex
    session = {
        "session_id": session_id,
        "merchant_id": merchant_id,
        "language": language,
        "occupation": None,
        "pending_question": None,
        "pending_trait": None,
        "question_index": 0,
        "answers": [],
        "completed": False,
    }
    VOICE_INTERVIEW_SESSIONS[session_id] = session
    return session


def _get_session(session_id: str | None, merchant_id: str | None, language: str) -> dict:
    if session_id and session_id in VOICE_INTERVIEW_SESSIONS:
        session = VOICE_INTERVIEW_SESSIONS[session_id]
        session["language"] = language
        if merchant_id:
            session["merchant_id"] = merchant_id
        return session
    return _new_session(merchant_id, language)


def _extract_occupation(answer_text: str, language: str) -> str:
    text = answer_text.strip()
    lowered = text.lower()
    occupation_markers = [
        "i am",
        "i'm",
        "i run",
        "i own",
        "my occupation is",
        "my business is",
        "ma ",
        "mero",
    ]
    for marker in occupation_markers:
        if marker in lowered:
            index = lowered.find(marker) + len(marker)
            candidate = text[index:].strip(" .,:;-")
            if candidate:
                return candidate[:80]
    return text[:80] if text else ("merchant" if _is_english(language) else "व्यापारी")


def _fallback_question(occupation: str, trait: str, language: str) -> str:
    if _is_english(language):
        questions = {
            "conscientiousness": f"As a {occupation}, how do you make sure suppliers, rent, or bills are paid on time when sales are slow?",
            "risk_aversion": f"If your {occupation} business has a bad week, what exact steps would you take before borrowing more money?",
            "honesty": f"What records can you show to prove your real daily sales, pending debts, and supplier payments?",
            "diligence": f"What weekly routine do you follow to track stock, sales, savings, and money owed?",
        }
        return questions.get(trait, f"What habit makes your {occupation} business reliable?")

    questions = {
        "conscientiousness": f"{occupation} काममा बिक्री कम हुँदा पनि आपूर्तिकर्ता, भाडा वा बिल समयमै तिर्न के गर्नुहुन्छ?",
        "risk_aversion": f"{occupation} काममा एक हप्ता घाटा भयो भने थप ऋण लिनु अघि तपाईं के कदम चाल्नुहुन्छ?",
        "honesty": "दैनिक बिक्री, बाँकी ऋण र आपूर्तिकर्ता भुक्तानी प्रमाणित गर्न तपाईं कुन रेकर्ड देखाउन सक्नुहुन्छ?",
        "diligence": "स्टक, बिक्री, बचत र तिर्न बाँकी रकम ट्र्याक गर्न तपाईं हरेक हप्ता के routine पालना गर्नुहुन्छ?",
    }
    return questions.get(trait, f"{occupation} कामलाई विश्वासिलो बनाउने तपाईंको मुख्य बानी के हो?")


def _generate_followup_question(session: dict) -> tuple[str, str | None]:
    occupation = session["occupation"] or "merchant"
    trait_item = TRAIT_SEQUENCE[session["question_index"]]
    trait = trait_item["trait"]
    language = session["language"]
    gen_key = os.getenv("GEMINI_API_KEY")

    if not gen_key:
        return _fallback_question(occupation, trait, language), "GEMINI_API_KEY is not set"

    response_language = "English" if _is_english(language) else "Nepali"
    previous_answers = " | ".join(item["answer"] for item in session["answers"][-3:])
    prompt = (
        "You are Saarthi AI conducting a fair trust interview for financial inclusion. "
        f"The merchant occupation is: {occupation}. "
        f"Ask exactly one short, natural question in simple {response_language}. "
        f"The question should test {trait_item['focus']} without sounding accusatory. "
        "Make it specific to the occupation and useful for credit trust scoring. "
        f"Previous answers: {previous_answers or 'none'}. "
        "Return only the question."
    )

    try:
        client = genai.Client(api_key=gen_key)
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.75,
                top_p=0.9,
                max_output_tokens=500,
            ),
        )
        question = (response.text or "").strip().replace("*", "")
        return question or _fallback_question(occupation, trait, language), None
    except Exception as exc:
        logger.error("Gemini follow-up question failed: %s", exc, exc_info=True)
        return _fallback_question(occupation, trait, language), str(exc)


def _fallback_score_answer(answer_text: str, trait: str) -> tuple[float, str]:
    text = answer_text.lower()
    score = 0.5
    strong_terms = [
        "record",
        "receipt",
        "daily",
        "weekly",
        "supplier",
        "saving",
        "save",
        "on time",
        "plan",
        "budget",
        "inventory",
        "stock",
        "ledger",
        "bank",
        "wallet",
        "esewa",
    ]
    weak_terms = ["don't know", "not sure", "maybe", "never", "hide", "late", "gamble"]

    score += min(0.3, sum(0.04 for term in strong_terms if term in text))
    score -= min(0.25, sum(0.06 for term in weak_terms if term in text))
    if any(char.isdigit() for char in text):
        score += 0.08
    if len(text.split()) >= 10:
        score += 0.07
    return clamp(score), f"Fallback {trait} score from answer specificity"


def _score_answer(answer_text: str, question: str, trait: str, occupation: str, language: str) -> tuple[float, str, str | None]:
    gen_key = os.getenv("GEMINI_API_KEY")
    if not gen_key:
        score, reason = _fallback_score_answer(answer_text, trait)
        return score, reason, "GEMINI_API_KEY is not set"

    prompt = (
        "Score this merchant interview answer for financial trust assessment. "
        "Return strict JSON only, no markdown. "
        'Schema: {"score": 0.0, "reason": "short reason"}. '
        "Score must be between 0 and 1. "
        f"Occupation: {occupation}. Trait: {trait}. Question: {question}. Answer: {answer_text}. "
        "Reward concrete habits, records, repayment discipline, realistic risk planning, and transparent proof. "
        "Penalize vague, evasive, reckless, or inconsistent answers."
    )

    try:
        client = genai.Client(api_key=gen_key)
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=300,
            ),
        )
        raw_text = (response.text or "").strip()
        match = re.search(r"\{.*\}", raw_text, flags=re.DOTALL)
        payload = json.loads(match.group(0) if match else raw_text)
        score = clamp(float(payload.get("score", 0.5)))
        reason = str(payload.get("reason", "Gemini scored the answer"))
        return score, reason, None
    except Exception as exc:
        logger.error("Gemini answer scoring failed: %s", exc, exc_info=True)
        score, reason = _fallback_score_answer(answer_text, trait)
        return score, reason, str(exc)


def _store_psychometric_score(session: dict, answer_text: str, score: float, reason: str) -> None:
    merchant_id = session.get("merchant_id")
    if not merchant_id:
        return

    payload = {
        "merchant_id": merchant_id,
        "question_id": f"VOICE-{session['session_id']}-{len(session['answers']) + 1}",
        "trait": session["pending_trait"],
        "answer": answer_text,
        "score": score,
        "reason": reason,
        "question": session["pending_question"],
        "occupation": session.get("occupation"),
    }
    PSYCHOMETRIC_RESPONSES.setdefault(merchant_id, []).append(payload)


def _interview_scores(session: dict) -> tuple[dict, float]:
    traits = {"conscientiousness": [], "risk_aversion": [], "honesty": [], "diligence": []}
    for answer in session["answers"]:
        if answer["trait"] in traits:
            traits[answer["trait"]].append(answer["score"])

    aggregated = {}
    for trait, scores in traits.items():
        aggregated[trait] = clamp(sum(scores) / len(scores)) if scores else 0.5

    overall = clamp(
        aggregated["conscientiousness"] * 0.35
        + aggregated["honesty"] * 0.35
        + aggregated["risk_aversion"] * 0.15
        + aggregated["diligence"] * 0.15
    )
    aggregated["overall"] = overall
    return aggregated, round(overall * 100, 1)


def _compose_completion(session: dict, interview_score: float) -> str:
    if _is_english(session["language"]):
        return (
            f"Your adaptive interview is complete. Your interview trust signal is {interview_score} out of 100, "
            "and it has been added to the merchant score."
        )
    return (
        f"तपाईंको अन्तर्वार्ता पूरा भयो। तपाईंको interview trust signal {interview_score} मध्ये 100 छ, "
        "र यो व्यापारी स्कोरमा थपिएको छ।"
    )


def _compose_question_intro(session: dict, question: str) -> str:
    occupation = session.get("occupation") or "merchant"
    if _is_english(session["language"]):
        if session["question_index"] == 0:
            return f"Got it, {occupation}. {question}"
        return question
    if session["question_index"] == 0:
        return f"ठीक छ, {occupation}. {question}"
    return question


def _adaptive_interview_reply(answer_text: str, language: str, merchant_id: str | None, session_id: str | None) -> dict:
    session = _get_session(session_id, merchant_id, language)
    clean_answer = answer_text.strip()
    ai_error = None
    score_error = None

    if session["completed"]:
        session = _new_session(merchant_id, language)

    if not session["occupation"]:
        if _is_greeting(clean_answer):
            assistant_text = (
                "Namaste! What is your occupation or business type?"
                if _is_english(language)
                else "नमस्ते! तपाईंको पेशा वा व्यवसाय के हो?"
            )
        else:
            session["occupation"] = _extract_occupation(clean_answer, language)
            question, ai_error = _generate_followup_question(session)
            session["pending_question"] = question
            session["pending_trait"] = TRAIT_SEQUENCE[session["question_index"]]["trait"]
            assistant_text = _compose_question_intro(session, question)
    else:
        if session["pending_question"] and session["pending_trait"]:
            score, reason, score_error = _score_answer(
                clean_answer,
                session["pending_question"],
                session["pending_trait"],
                session["occupation"],
                language,
            )
            session["answers"].append({
                "trait": session["pending_trait"],
                "question": session["pending_question"],
                "answer": clean_answer,
                "score": score,
                "reason": reason,
            })
            _store_psychometric_score(session, clean_answer, score, reason)
            session["question_index"] += 1

        if session["question_index"] >= len(TRAIT_SEQUENCE):
            session["completed"] = True
            trait_scores, interview_score = _interview_scores(session)
            assistant_text = _compose_completion(session, interview_score)
            return {
                "assistant_text": assistant_text,
                "session": session,
                "trait_scores": trait_scores,
                "interview_score": interview_score,
                "completed": True,
                "ai_error": ai_error,
                "score_error": score_error,
            }

        question, ai_error = _generate_followup_question(session)
        session["pending_question"] = question
        session["pending_trait"] = TRAIT_SEQUENCE[session["question_index"]]["trait"]
        assistant_text = _compose_question_intro(session, question)

    trait_scores, interview_score = _interview_scores(session)
    return {
        "assistant_text": assistant_text,
        "session": session,
        "trait_scores": trait_scores,
        "interview_score": interview_score,
        "completed": session["completed"],
        "ai_error": ai_error,
        "score_error": score_error,
    }


def _synthesize_speech(assistant_text: str) -> tuple[str | None, str | None]:
    el_key = os.getenv("ELEVENLABS_API_KEY")
    if not el_key:
        return None, "ELEVENLABS_API_KEY is not set"

    voice_id = os.getenv("ELEVENLABS_VOICE_ID", DEFAULT_ELEVENLABS_VOICE_ID)
    try:
        client = ElevenLabs(api_key=el_key)
        audio_stream = client.text_to_speech.convert(
            voice_id,
            text=assistant_text,
            model_id=os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2"),
            output_format="mp3_44100_128",
        )

        audio_bytes = b"".join(chunk for chunk in audio_stream if chunk)
        if not audio_bytes:
            return None, "ElevenLabs returned empty audio"

        encoded_audio = b64encode(audio_bytes).decode("ascii")
        return f"data:audio/mpeg;base64,{encoded_audio}", None
    except Exception as exc:
        logger.error("ElevenLabs speech synthesis failed: %s", exc, exc_info=True)
        return None, str(exc)


def create_voice_response(
    answer_text: str,
    language: str = "nepali",
    merchant_id: str | None = None,
    session_id: str | None = None,
):
    """
    Run an adaptive voice interview turn and synthesize Saarthi's next question.
    """
    interview = _adaptive_interview_reply(answer_text, language, merchant_id, session_id)
    assistant_text = interview["assistant_text"]
    audio_url, audio_error = _synthesize_speech(assistant_text)
    session = interview["session"]

    result = {
        "assistant_text": assistant_text,
        "voice_url": audio_url,
        "language": language,
        "spoken": audio_url is not None,
        "session_id": session["session_id"],
        "merchant_id": session.get("merchant_id"),
        "occupation": session.get("occupation"),
        "question_number": session["question_index"] + (0 if session["completed"] else 1),
        "completed": interview["completed"],
        "interview_score": interview["interview_score"],
        "psychometric_traits": interview["trait_scores"],
        "_session_answers": session.get("answers", []),
    }
    if interview.get("ai_error"):
        result["ai_error"] = interview["ai_error"]
    if interview.get("score_error"):
        result["score_error"] = interview["score_error"]
    if audio_error:
        result["audio_error"] = audio_error
    return result
