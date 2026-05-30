# Saarthi Backend

Saarthi is a mobile-first trust infrastructure backend designed to score unbanked merchants using alternative financial signals, economic relationships, community trust, and psychometric insights.

## Quick Start

1. Create and activate a Python virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Run the server:
   ```powershell
   uvicorn main:app --reload
   ```
4. Open the API docs:
   `http://localhost:8000/docs`

## API Endpoints

- `GET /` - service status
- `GET /health` - health check
- `GET /api/merchants` - list merchants
- `GET /api/merchants/{merchant_id}` - merchant profile
- `POST /api/trust/evaluate` - compute trust score
- `POST /api/voice/interview` - voice-first interview helper

## Notes

This backend is designed for the Saarthi case study: trust beyond collateral, building alternative financial identity for Nepalese MSMEs.
