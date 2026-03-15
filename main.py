import pandas as pd
import requests
import os
import asyncio
import edge_tts
from deep_translator import GoogleTranslator
from concurrent.futures import ThreadPoolExecutor
from tqdm import tqdm

# 1. So'zlarni olish
url = "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/en/en_50k.txt"
words = requests.get(url).text.splitlines()[:50000]

# 2. Bitta so'z ustida ishlash (Bepul usul)
def process_word(word):
    try:
        # Tarjima
        translator = GoogleTranslator(source='en', target='uz')
        translation = translator.translate(word)
        example = "This is an example sentence for " + word # Buni yanada murakkablashtirish mumkin
        
        # Ovoz (Edge-TTS - 100% bepul)
        file_path = f"audio/{word}.mp3"
        if not os.path.exists(file_path):
            communicate = edge_tts.Communicate(example, "en-US-AnaNeural")
            asyncio.run(communicate.save(file_path))
            
        return [word, translation, example, f"https://your-site.netlify.app/audio/{word}.mp3"]
    except:
        return [word, "", "", ""]

# 3. Parallel ishlash (Tezlik uchun)
os.makedirs("audio", exist_ok=True)
results = []
with ThreadPoolExecutor(max_workers=5) as executor: # Byudjet yo'qligi uchun workers sonini kamroq qo'yamiz
    results = list(tqdm(executor.map(process_word, words), total=len(words)))

# 4. CSV ga saqlash
pd.DataFrame(results, columns=['word', 'translation', 'example_sentence', 'audio_url']).to_csv("supabase_import.csv", index=False)