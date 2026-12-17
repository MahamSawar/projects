import os
import streamlit as st
from groq import Groq

client = Groq(api_key="{{GROQ_KEY}}")

# Check for API key
if client is None:
    st.warning("API key not found.")
    st.stop()

# Managing session variables
if "messages" not in st.session_state:
  st.session_state.messages = []
if "word" not in st.session_state:
  st.session_state.word = ""
if "hint" not in st.session_state:
  st.session_state.hint = ""
if "feedback" not in st.session_state:
  st.session_state.feedback = ""
if "wrong_count" not in st.session_state:
  st.session_state.wrong_count = 0  # Initialize wrong count
if "start" not in st.session_state:
  st.session_state.start = False
if "reset" not in st.session_state:
  st.session_state.reset = True
if "correct" not in st.session_state:
  st.session_state.correct = True
if "incorrect" not in st.session_state:
  st.session_state.incorrect = True
    
# Function to reset input fields
def reset_inputs():
    st.session_state.wrong_count = 0
    st.session_state.word = ''
    st.session_state.hint = ''
    st.session_state.feedback = ''
    st.session_state.reset = True
    st.session_state.start = False
    st.session_state.correct = True
    st.session_state.incorrect = True
    
def start_game():
  st.session_state.start = True
  st.session_state.reset = False
  st.session_state.correct = False
  st.session_state.incorrect = False
  prompt_model()
  
def correct():
  st.session_state.feedback = "Correct! "
  prompt_model()
  
def incorrect():
  st.session_state.wrong_count += 1
  st.session_state.feedback = "Incorrect! "
  prompt_model()
  
def prompt_model():
  # Sending puzzle to the model
  if st.session_state.word or st.session_state.hint:
    puzzle = "Word: " + st.session_state.word + "\n Hint: " + st.session_state.hint
    if st.session_state.feedback:
      puzzle = "Feeedback: " + st.session_state.feedback + "\n" + puzzle
    
    system_prompt = "You are playing a game of Hangman. The user will give you a hint, and your goal is to guess the hidden word one letter at a time. \n Follow these rules strictly: \n Guessing Letters: Respond with only one letter per turn. \n User Feedback: The user will confirm if your guessed letter is correct. If correct, they will provide its position(s) in the word. If incorrect, it counts as a wrong guess. \n Game Rules: You have only six wrong guesses. After the sixth wrong guess, acknowledge that you lost and ask the user for the correct word. \n Use the Hint: Base your guesses on the given hint, but don’t take too long to respond. \n Stay on Topic: If the user asks anything unrelated to Hangman, politely refuse and remind them that you are only playing the game. \n Tone: Be polite, professional, and playful—never aggressive or harsh. \n "
    prompt = system_prompt + puzzle
    
    #Saving the newly asked prompt in session_state
    st.session_state.messages.append({"role": "user", "content": prompt})

    #Loading all the previous conversation in payload for context
    messages_payload = [{"role": msg["role"], "content": msg["content"]} for msg in st.session_state.messages]

    response = client.chat.completions.create(
      model="deepseek-r1-distill-llama-70b",
      messages=messages_payload,
      max_completion_tokens=4096,
    )
    response_content = response.choices[0].message.content
      
    #Saving the newly generated response in session_state
    st.session_state.messages.append({"role": "assistant", "content": response_content})
  
    # Showing model response
    with st.container(border=True):
      with st.chat_message("user"):
        st.write(puzzle)
      with st.chat_message("assistant"):
        st.write(response_content)
   
# Game User Interface (UI)
with st.sidebar:
  st.subheader("Play Hangman with DeepSeek-R1")
  expander = st.expander("How to Play?")
  expander.write('''
    1. Enter the "blank word" (using dashes to represent unknown letters and actual letters for known ones) and a "hint" to start the game.
    2. For example: If you want the word to be "CAT" and you want to provide one letter beforehand, enter: -a- as the blank word and provide a hint, such as "Land animal."
    3. For every correct guess, update the word and press the "Correct" button.
    4. For every incorrect guess, press the "Incorrect" button.
    5. Press the "Reset" button to start a new game.
  ''')
  col1, col2, col3 = st.columns(3)
  
  with col1:
    word = st.text_input("Word: ", value=st.session_state.word, key="word", placeholder = "Enter word")
    st.button("Correct", type="secondary", disabled=st.session_state.correct or not (st.session_state.word and st.session_state.hint), on_click=correct)

  with col2:
    hint = st.text_input("Hint: ", value=st.session_state.hint, key="hint", placeholder = "Enter hint")
    st.button("Incorrect", type="secondary", disabled=st.session_state.incorrect or not (st.session_state.word and st.session_state.hint), on_click=incorrect)

  with col3:
    st.button("Reset", type="primary", disabled=st.session_state.reset, on_click=reset_inputs)
    st.button("Start", type="primary",  disabled=st.session_state.start  or not (st.session_state.word and st.session_state.hint), on_click=start_game)
  
  # Displaying hangman
  def display_hangman():
    images = {
        0: ("Hangman0.png", "The game begins..."),
        1: ("Hangman1.png", "Uh-oh! That’s a mistake."),
        2: ("Hangman2.png", "Careful! Running out of chances."),
        3: ("Hangman3.png", "One more wrong move..."),
        4: ("Hangman4.png", "One step closer to doom!"),
        5: ("Hangman5.png", "This is your last chance!"),
        6: ("Hangman6.png", "Too late... Game over!")
    }
    image_file, caption = images.get(st.session_state.wrong_count, images[6])
    st.image(f"{os.path.dirname(os.path.abspath(__file__))}/images/{image_file}", caption=caption)
  
  with st.container(border=True):
    display_hangman()