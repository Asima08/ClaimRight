# ClaimRight
See government schemes, check which you may qualify for, and hear them in Tamil. Talk to it in Tamil: it asks only what it needs, and fixed rules decide the matches.

## Sarvam products
Sarvam Translate, Bulbul (text to speech), Saaras (speech to text), Sarvam 105B (reads facts from speech)

## Run
1. Copy `.env.example` to `.env` and add your key
2. `python -m pip install -r requirements.txt`
3. `python app.py`, then open http://127.0.0.1:5000

Scheme data is a starter guide. Verify rules on the official sites.


## UI refresh (December 2026)
The existing Flask application has been visually refreshed using the Deep Graphite
(#17232C), Cloud White (#F7F9FA), and Sunshine Yellow (#FFD928) design system.
Existing Flask routes, scheme data/rules, and Sarvam AI request handlers have
been retained. The refresh updates the shared navigation/footer and the existing
home, scheme directory, eligibility, scheme detail, About, and Transparency
templates, along with responsive CSS and the eligibility UI labels.

The current codebase does not include authentication, registration, a user
dashboard, a persistent user database, government directory filters, or a
statistics data source. These have not been represented as working features
or fabricated as part of the visual refresh.
