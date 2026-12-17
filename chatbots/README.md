# Chatbots

Two small [Streamlit](https://streamlit.io/) apps that talk to open language models through hosted APIs.

| Folder | App | API | Model in the code |
|---|---|---|---|
| `llama3` | General chat with adjustable settings | [Together AI](https://www.together.ai/) | `meta-llama/Llama-3-70b-chat-hf` |
| `deepseek` | Hangman, where the model guesses your word | [Groq](https://groq.com/) | `deepseek-r1-distill-llama-70b` |

Both apps keep the conversation in Streamlit's session state and send it with each request, so the model remembers earlier messages.

## Setup

```bash
git clone https://github.com/MahamSawar/projects.git
cd projects/chatbots
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install streamlit together groq
```

Then replace the API key placeholder near the top of the app you want to run. Don't commit your real key.

| File | Placeholder | Key from |
|---|---|---|
| `llama3/app.py` | `{{Your API key here}}` | Together AI |
| `deepseek/app.py` | `{{GROQ_KEY}}` | Groq |

## Llama 3 chat

```bash
streamlit run llama3/app.py
```

Use the sidebar to change temperature, top-p, top-k, maximum tokens and repetition penalty.

If the API says the model isn't available, change `model` in `llama3/app.py` to a chat model that Together AI currently offers. Older models are [retired regularly](https://docs.together.ai/docs/deprecations).

## Hangman with DeepSeek-R1

**Two changes are needed before this app will run:**

1. **Model:** Groq [shut down](https://console.groq.com/docs/deprecations) `deepseek-r1-distill-llama-70b` in October 2025. Change `model` in `deepseek/app.py` to a current one, such as `openai/gpt-oss-120b`.
2. **Images:** the drawings (`Hangman0.png` to `Hangman6.png`) aren't in this repo. Add your own and update the `/usercode/data/` path in `display_hangman()`.

```bash
streamlit run deepseek/app.py
```

How to play:

1. Enter the word with dashes for hidden letters (for example, `-a-` for "cat") and a hint, then press **Start**.
2. The model guesses one letter at a time.
3. If it's right, fill in the letter and press **Correct**. If it's wrong, press **Incorrect**.
4. The model loses after six wrong guesses. Press **Reset** to play again.
