import re
import random
from rapidfuzz import fuzz

from datetime import datetime
import os
import time
from google import genai


def get_gemini_response(message):
    api_key = os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.6-flash",
                contents=message
            )
            return response.text

        except Exception as e:
            if attempt == 2:
                raise e

            time.sleep(2)


def get_response(message):
    message = message.lower().strip()

    # Normalize punctuation and repeated spaces
    message = re.sub(r"[^\w\s']", " ", message)
    message = re.sub(r"\s+", " ", message).strip()

    # ---------------- GREETING INTENT ----------------
    single_greetings = [
        'hello', 'hye', 'hey', 'hi',
        'morning', 'afternoon', 'goodafternoon'
    ]

    greeting_phrases = [
        'good morning', 'good evening',
        'good afternoon', 'good after noon',
        'after noon'
    ]

    greet = False

    # Step 1: Regex matching
    all_greetings = single_greetings + greeting_phrases
    pattern = r'\b(?:' + '|'.join(
        re.escape(g) for g in all_greetings
    ) + r')\b'

    greet = bool(re.search(pattern, message))

    # Step 2: Fuzzy matching fallback
    if not greet:
        words = message.split()

        for word in words:
            for G in single_greetings:
                if fuzz.ratio(word, G) >= 80:
                    greet = True
                    break

            if greet:
                break

        # Check common greeting phrase variations
        if not greet:
            for phrase in greeting_phrases:
                if fuzz.ratio(message, phrase) >= 85:
                    greet = True
                    break
    #-----------greeting Reply-----------#
    GR=['Hello! how can i help you','Hi! What would you like to know?','Hey! What can I do for you?',
          'Hey! Nice to see you!',"Hi! How's it going?",'Hey there! Talkzy is ready! ✨',"Hi! I'm happy to chat with you."]
    Tr=random.choice(GR)

    # ---------------- GOODBYE INTENT ----------------
    single_goodbyes = ['bye', 'byee', 'goodbye']
    goodbye_phrases = [
        'see you', 'good bye', 'see you later',
        'bye talkzy', 'take care'
    ]

    Goodbye = False

    all_goodbyes = single_goodbyes + goodbye_phrases
    pattern1 = r'\b(?:' + '|'.join(
        re.escape(b) for b in all_goodbyes
    ) + r')\b'

    Goodbye = bool(re.search(pattern1, message))

    if not Goodbye:
        words = message.split()

        for word in words:
            for B in single_goodbyes:
                if fuzz.ratio(word, B) >= 80:
                    Goodbye = True
                    break

            if Goodbye:
                break

        if not Goodbye:
            for phrase in goodbye_phrases:
                if fuzz.partial_ratio(message, phrase) >= 90:
                    Goodbye = True
                    break

    # ---------------- THANK-YOU INTENT ----------------
    Thank = [
        'thanks', 'thanku', 'thank you',
        'many thanks', 'thanku so much',
        'thank you so much', 'thanks a lot',
        'tku', 'thnk'
    ]

    tk = False

    # First, check known thank-you phrases
    pattern2 = r'\b(?:' + '|'.join(
        re.escape(t) for t in Thank
    ) + r')\b'

    tk = bool(re.search(pattern2, message))

    # Fuzzy fallback for individual words
    if not tk:
        words = message.split()

        for word in words:
            for T in Thank:
                if ' ' not in T and fuzz.ratio(word, T) >= 80:
                    tk = True
                    break

            if tk:
                break

    # --------------Help Intent--------------#
    
    # Help and Capability Intent
    help_phrases = [
        'what can you do',
        'how can you help me',
        'what are your features',
        'what can you help me with',
        'help me',
        'what are your capabilities',
        'how do you work',
        'what do you do',
        'help'
    ]

    Help = False

    pattern2 = r'\b(?:' + '|'.join(
        re.escape(H) for H in help_phrases
    ) + r')\b'

    Help = bool(re.search(pattern2, message))

    if Help:
        help_response = (
            "I'm Talkzy! I can chat with you, recognize greetings "
            "and thank-you messages, and answer basic questions. "
            "I'm still learning new capabilities!"
        )
    
    # -------------About Talkzy Intent--------------#
    about_phrases = [
        'what is your name',
        'who are you',
        'are you a chatbot',
        'tell me about yourself',
        'what should i call you',
        'who created you',
        'who you',
        'your name',
        'what about you',

    ]

    About = False

    pattern3 = r'\b(?:' + '|'.join(
        re.escape(A) for A in about_phrases
    ) + r')\b'

    About = bool(re.search(pattern3, message))

    if About:
        about_response = (
            "I'm Talkzy, your chatbot assistant! "
            "I'm here to chat with you and answer  questions."
        )

    
    #--------------- Small Talk Intent----------------#
    small_talk_phrases = [
        'how are you',
        'how are you doing',
        'how is it going',
        'how are things',
        'are you doing well',
        'how is your day',
        'what is up',
        "what's up",
        'what is going',
        'how you'
    ]

    SmallTalk = False

    pattern4 = r'\b(?:' + '|'.join(
        re.escape(S) for S in small_talk_phrases
    ) + r')\b'

    SmallTalk = bool(re.search(pattern4, message))

    if SmallTalk:
        small_talk_response = (
            "I'm doing great, thanks for asking! "
            "How are you doing?"
        )


    # -------------Mood and Emotions Intent------------#
    happy_phrases = [
        'i am happy',
        "i'm happy",
        'i am feeling good',
        'i feel great',
        'i am excited',
        'i am so happy',
    
    ]

    sad_phrases = [
        'i am sad',
        "i'm sad",
        'i feel sad',
        'i am feeling low',
        'i feel lonely',
        'i am upset'
    ]

    Happy = False
    Sad = False

    happy_pattern = r'\b(?:' + '|'.join(
        re.escape(H) for H in happy_phrases
    ) + r')\b'

    sad_pattern = r'\b(?:' + '|'.join(
        re.escape(S) for S in sad_phrases
    ) + r')\b'

    Happy = bool(re.search(happy_pattern, message))
    Sad = bool(re.search(sad_pattern, message))

    if Happy:
        mood_response = (
            "That's wonderful! I'm glad you're feeling happy. 😊"
            "i think something good happens with you"
        )
    elif Sad:
        mood_response = (
            "I'm sorry you're feeling this way. "
            "I'm here to listen if you'd like to talk."
        )

    
    # -----------Affirmation and Negation Intent--------------#
    affirmation_phrases = [
        'yes',
        'yeah',
        'yep',
        'sure',
        'of course',
        'absolutely',
        'correct',
        "that's right"
    ]

    negation_phrases = [
        'no',
        'nope',
        'nah',
        'not really',
        "i don't think so",
        'absolutely not',
        "that's wrong"
    ]

    Affirmation = False
    Negation = False

    affirmation_pattern = r'\b(?:' + '|'.join(
        re.escape(A) for A in affirmation_phrases
    ) + r')\b'

    negation_pattern = r'\b(?:' + '|'.join(
        re.escape(N) for N in negation_phrases
    ) + r')\b'

    Affirmation = bool(re.search(affirmation_pattern, message))
    Negation = bool(re.search(negation_pattern, message))

    if Affirmation:
        affirmation_response = "Got it! 😊"
    elif Negation:
        negation_response = "No problem! Let me know what you prefer."
    



    
    # --------Apology Intent--------#
    apology_phrases = [
        'sorry',
        "i'm sorry",
        'i am sorry',
        'my mistake',
        'i apologize',
        'please forgive me',
        'i made a mistake',
        'my apologies'
    ]

    Apology = False

    apology_pattern = r'\b(?:' + '|'.join(
        re.escape(A) for A in apology_phrases
    ) + r')\b'

    Apology = bool(re.search(apology_pattern, message))

    if Apology:
        apology_response = (
            "That's okay! No worries. "
            "How can I help you?"
        )

    
    #----------- Compliments Intent----------#
    compliment_phrases = [
        'you are amazing',
        "you're amazing",
        'you are awesome',
        "you're awesome",
        'you are helpful',
        'you are intelligent',
        'you are smart',
        'good job',
        'well done',
        'you are the best'
    ]

    Compliment = False

    compliment_pattern = r'\b(?:' + '|'.join(
        re.escape(C) for C in compliment_phrases
    ) + r')\b'

    Compliment = bool(re.search(compliment_pattern, message))

    if Compliment:
        compliment_response = (
            "Thank you! 😊 I'm glad I could make your experience better."
        )


    
    # Time and Date Intent
    time_phrases = [
        'what time is it',
        'tell me the time',
        'current time',
        'time now',
        'time',
        'what is time',
        'time now',
        'tell me time'
    ]

    date_phrases = [
        "what is today's date",
        'what is the date today',
        'today date',
        'current date',
        'what day is it today',
        "today's date",
        'date today',
        'date',
        'todays date',
        "tell me today's date",
        'tell me date today',
        'tell me today date'
    ]

    TimeIntent = False
    DateIntent = False

    time_pattern = r'\b(?:' + '|'.join(
        re.escape(T) for T in time_phrases
    ) + r')\b'

    date_pattern = r'\b(?:' + '|'.join(
        re.escape(D) for D in date_phrases
    ) + r')\b'

    TimeIntent = bool(re.search(time_pattern, message))
    DateIntent = bool(re.search(date_pattern, message))

    if TimeIntent:
        time_response = (
            "The current time is "
            + datetime.now().strftime("%I:%M %p")
        )
    elif DateIntent:
        date_response = (
            "Today's date is "
            + datetime.now().strftime("%d %B %Y")
        )


    
    # -----------Repeat and Clarification Intent---------#
    repeat_phrases = [
        'repeat that',
        'repeat it',
        'say that again',
        'say it again',
        'can you repeat',
        'repeat your answer'
    ]

    clarification_phrases = [
        'what do you mean',
        'explain that',
        'can you explain',
        'i do not understand',
        "i don't understand",
        'i am confused',
        'please clarify'
    ]

    Repeat = False
    Clarification = False

    repeat_pattern = r'\b(?:' + '|'.join(
        re.escape(R) for R in repeat_phrases
    ) + r')\b'

    clarification_pattern = r'\b(?:' + '|'.join(
        re.escape(C) for C in clarification_phrases
    ) + r')\b'

    Repeat = bool(re.search(repeat_pattern, message))
    Clarification = bool(re.search(clarification_pattern, message))

    if Repeat:
        repeat_response = (
            "I can repeat my previous answer. "
            "For now, please tell me which part you'd like repeated."
        )
    elif Clarification:
        clarification_response = (
            "No problem! Which part would you like me to explain "
            "more clearly?"
        )




    # ---------------- RESPONSE SELECTION ----------------
    if greet:
        return Tr
    elif greet and tk:
        return 'Hello! You are welcome. How can I help you?'

    elif tk:
        return random.choice([
            'You are welcome!',
            'My pleasure!'
        ])
    elif Help == True:
       return help_response

    
    elif TimeIntent == True:
       return time_response

    elif DateIntent == True:
       return date_response

    elif Apology == True:  
       return apology_response
    

    
    elif Repeat == True:
       return repeat_response
    elif Clarification == True:
        return clarification_response

    
    elif Compliment == True:
       return compliment_response


    
    elif Affirmation == True:
        return affirmation_response
    elif Negation == True:
       return negation_response

        
    elif Happy == True:
       return mood_response
    elif Sad == True:
        return mood_response


    elif About == True:
       return about_response
    
    elif SmallTalk == True:
       return small_talk_response

    elif greet and Goodbye:
        return 'Hello! Goodbye, take care!'

    

    elif Goodbye:
        return 'Bye bye! See you later!'

    
    else:
       try:
          return get_gemini_response(message)
       except Exception as e:
           print("Gemini API Error:", e)
           return (
            "Sorry, I'm having trouble finding an answer right now. "
            "Please try again in a moment."
          )


