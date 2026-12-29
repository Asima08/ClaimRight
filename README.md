# ClaimRight 🪔
### Your benefit, in your language.

Many families miss government schemes, not because they don't qualify, but because nobody told them in words they understand. ClaimRight helps people in Tamil Nadu discover schemes by speaking, typing or uploading a document.

> Built for the Sarvam Year-End Hackathon 2026 (Open Initiative)

## A story
A Class 11 student wants to know what help is available. She asks in Tamil,Hindi, answers a few short questions, sees possible matches with the reasons and documents needed, and visits the listed website to confirm.

## What you can do
- **Browse 78 schemes** from the central and Tamil Nadu governments
- **Check eligibility** by form, voice or text
- **Ask ClaimRight AI** by typing or speaking your question
- **Understand a document:** upload a scheme PDF or image and get a plain explanation
- **Switch the interface between English, Tamil and Hindi**
- **Read and listen to scheme summaries in Tamil or Hindi**
- **Use Tamil, Hindi or English for the eligibility voice assistant**
- **Choose English, Tamil or Hindi for document explanations**

## Powered by Sarvam AI
| Product | Role in ClaimRight |
|---|---|
| Saaras | Understands spoken answers in the eligibility checker |
| Sarvam 105B | Understands answers, answers questions, explains documents |
| Bulbul | Speaks in Tamil, Hindi and English |
| Sarvam Translate | Translates pages into Tamil and Hindi |
| Document AI | Reads uploaded documents |


## Honest by design
**The eligibility checker uses fixed rules, not AI guesses.** Sarvam AI understands the person; the rules decide the possible matches. AI answers and explanations can be wrong, so always confirm with the official authority.

## How it works
```
Question → Dictate → Sarvam 105B → answer
Voice → Saaras → Sarvam 105B → fixed rules → matches → Bulbul
Document → Document AI → Sarvam 105B → explanation
```

## Run it
```bash
python -m pip install -r requirements.txt
cp .env.example .env    # add your Sarvam API key
python app.py
```
Open http://127.0.0.1:5000

**Built with:** Python, Flask, HTML, CSS, JavaScript

## Privacy and limits
- Voice, text and uploaded documents are sent to Sarvam for processing. Use sample documents only.
- Scheme data is simplified and not all of it is verified.
- ClaimRight is an independent project, not a government website.

## What's next
Verify scheme details against official sources and deploy a public live demo.
