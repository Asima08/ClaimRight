# ClaimRight – Final Code Check

## Changes in this revision
- Added an English / Tamil / Hindi language selector.
- Added Sarvam Translate support for Tamil and Hindi page text, with a persistent translation cache.
- Added Tamil, Hindi and English selection for the eligibility voice assistant (speech recognition, spoken prompts and spoken replies).
- Added language-aware Ask ClaimRight AI responses and voice dictation.
- Added an explanation-language selector for Document AI output.
- Kept the existing scheme data, eligibility rules, account flow, saved schemes and visual styling.

## Checks completed
- Python syntax compilation: all 6 Python files passed.
- JavaScript syntax check: passed.
- Scheme registry: 78 schemes loaded, 78 unique IDs.
- Scheme category and department mappings: all present.
- Eligibility rule functions: no exceptions across the tested age, occupation, gender and yes/no combinations.

## Important verification limit
A live end-to-end run against Sarvam could not be performed in this audit environment because the project does not include an API key and Flask is not installed in the audit runtime. The API-dependent features must be tested with your own `SARVAM_API_KEY`, internet connection and installed `requirements.txt`.

## Before the hackathon demo
1. Create `.env` from `.env.example`.
2. Add your Sarvam API key and a strong random `FLASK_SECRET_KEY`.
3. Install packages with `python -m pip install -r requirements.txt`.
4. Start the app using `python app.py`.
5. Test the language selector on Home, Schemes, Eligibility, Ask AI and Document AI.
6. Test Tamil and Hindi speech using a microphone on `localhost` or an HTTPS deployment.
7. Test document explanations separately in English, Tamil and Hindi.
8. Verify scheme benefits, eligibility conditions, dates and application links against official government sources before presenting them as current facts.

ClaimRight is an independent hackathon project, not a government service. Its scheme rules are simplified discovery guidance, not official eligibility decisions.
