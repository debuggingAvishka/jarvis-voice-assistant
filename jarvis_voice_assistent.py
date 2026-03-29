import speech_recognition as sr
import webbrowser
import time
import pyttsx3
import datetime
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("API key not found. Please set GROQ_API_KEY in .env file.")

client = Groq(api_key=API_KEY)

# Initialize TTS engine ONCE
engine = pyttsx3.init()

def speak(text):
    print("Jarvis:", text)
    engine.say(text)
    engine.runAndWait()

def ask_llm(prompt):
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are Jarvis, a helpful voice assistant."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return "Sorry, I couldn't process that."

def process_command(command):
    command = command.lower()

    # 🔹 Basic commands (no API needed)
    if "time" in command:
        current_time = datetime.datetime.now().strftime("%H:%M")
        speak(f"The time is {current_time}")
        return

    elif "open google" in command:
        webbrowser.open("https://www.google.com")
        speak("Opening Google")
        return

    elif "open youtube" in command:
        webbrowser.open("https://www.youtube.com")
        speak("Opening YouTube")
        return

    # 🔹 Otherwise use LLM
    response = ask_llm(command)
    speak(response)

def listen_for_command(recognizer, source):
    audio = recognizer.listen(source)
    return recognizer.recognize_google(audio, language="en-US")

def main():
    speak("Initializing Jarvis")

    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)

        while True:
            try:
                print("Listening for wake word...")

                audio = recognizer.listen(source, timeout=5, phrase_time_limit=3)
                word = recognizer.recognize_google(audio, language="en-US")

                print("You said:", word)

                if "jarvis" in word.lower():
                    speak("Yes?")
                    print("Jarvis Active...")

                    command = listen_for_command(recognizer, source)
                    print("Command:", command)

                    process_command(command)

            except sr.WaitTimeoutError:
                continue
            except sr.UnknownValueError:
                print("Could not understand audio")
            except Exception as e:
                print("Error:", e)

if __name__ == "__main__":
    main()