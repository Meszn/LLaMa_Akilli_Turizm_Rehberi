import streamlit as st
import time
import os
import re
import pandas as pd
import speech_recognition as sr
from gtts import gTTS
from deep_translator import GoogleTranslator
from geopy.geocoders import Nominatim
from duckduckgo_search import DDGS

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_classic.memory import ConversationBufferMemory
from langchain_core.callbacks.base import BaseCallbackHandler

# --- Sayfa Ayarlari ---
st.set_page_config(
    page_title="Gelişmiş Turizm Asistanı",
    page_icon="🌍",
    layout="wide"
)

# --- Session State ---
if "memory" not in st.session_state:
    st.session_state.memory = ConversationBufferMemory(return_messages=True)
if "ui_messages" not in st.session_state:
    st.session_state.ui_messages = []

# --- Yan Menü (Sidebar) ---
st.sidebar.title("Ayarlar ve Modlar ⚙️")
app_mode = st.sidebar.radio("Çalışma Modu", ["Sohbet Modu", "Rota Oluşturucu"])
use_web_search = st.sidebar.checkbox("Canlı Web Araması (RAG)", value=False)
read_aloud = st.sidebar.checkbox("Cevapları Sesli Oku (TTS)", value=False)

st.title("Türkiye'nin Gelişmiş Turizm Asistanı 🌍")
st.markdown("Sesli veya yazılı olarak gezi önerileri alabilir, haritada görebilir ve seyahat rotaları oluşturabilirsiniz.")

# --- Harita Fonksiyonu ---
def show_map_if_needed(text):
    match = re.search(r'\[MAP:(.*?)\]', text)
    if match:
        place_name = match.group(1).strip()
        try:
            geolocator = Nominatim(user_agent="tourist_bot")
            location = geolocator.geocode(place_name)
            if location:
                df = pd.DataFrame({'lat': [location.latitude], 'lon': [location.longitude]})
                st.map(df, zoom=10)
                st.info(f"📍 Harita Konumu: {place_name}")
        except:
            pass

# --- Custom Callback Handler (Cümle Cümle Streaming Çeviri) ---
class SentenceTranslatorHandler(BaseCallbackHandler):
    def __init__(self, placeholder):
        self.placeholder = placeholder
        self.current_sentence_en = ""
        self.full_translated_text = ""
        self.translator = GoogleTranslator(source='en', target='tr')
        
    def on_llm_new_token(self, token: str, **kwargs) -> None:
        self.current_sentence_en += token
        if any(punct in token for punct in ['.', '!', '?', '\n']):
            text_to_translate = self.current_sentence_en.strip()
            if len(text_to_translate) > 1:
                try:
                    translated = self.translator.translate(text_to_translate)
                    if translated:
                        # Orijinal token'daki yeni satirlari koru (Markdown listeleri ve paragraflari icin onemli)
                        newlines = "\n" * self.current_sentence_en.count('\n')
                        self.full_translated_text += translated + newlines + " "
                        
                        display_text = re.sub(r'\[MAP:(.*?)\]', '', self.full_translated_text)
                        self.placeholder.markdown(display_text + "▌")
                except:
                    pass
            elif '\n' in self.current_sentence_en:
                # Sadece yeni satir geldiyse dogrudan ekle
                self.full_translated_text += "\n" * self.current_sentence_en.count('\n')
                
            self.current_sentence_en = ""
                
    def on_llm_end(self, response, **kwargs) -> None:
        text_to_translate = self.current_sentence_en.strip()
        if len(text_to_translate) > 0:
            try:
                translated = self.translator.translate(text_to_translate)
                if translated:
                    self.full_translated_text += translated + " "
            except:
                pass
        display_text = re.sub(r'\[MAP:(.*?)\]', '', self.full_translated_text)
        self.placeholder.markdown(display_text)

# --- Arayüz - Sohbet Gecmisi ---
for msg in st.session_state.ui_messages:
    st.chat_message(msg["role"]).write(msg["content"])
    
# --- Girdi Alanlari ---
user_input_text = st.chat_input("Soru veya rota isteğinizi buraya yazın...")

st.sidebar.markdown("---")
st.sidebar.subheader("🎙️ Sesli Komut")
st.sidebar.info("Buradan mikrofonunuzla doğrudan soru sorabilirsiniz.")
user_input_audio = st.sidebar.audio_input("Sesli Soru Sorun")

user_input = None

if user_input_audio is not None:
    # Ses dosyasini gecici olarak kaydet ve oku
    with open("temp_audio.wav", "wb") as f:
        f.write(user_input_audio.getvalue())
        
    r = sr.Recognizer()
    with sr.AudioFile("temp_audio.wav") as source:
        audio_data = r.record(source)
        try:
            with st.spinner("Sesiniz metne çevriliyor..."):
                user_input = r.recognize_google(audio_data, language="tr-TR")
                st.success(f"Anlaşılan Ses: {user_input}")
        except:
            st.error("Ses anlaşılamadı. Lütfen tekrar deneyin veya yazılı giriş yapın.")

if user_input_text:
    user_input = user_input_text

if user_input:
    # 1. Kullanici mesajini UI'da goster
    st.session_state.ui_messages.append({"role": "user", "content": user_input})
    if not user_input_text: # Sadece sesliyse (text degilse) chat balonunda gosterelim
        with st.chat_message("user"):
            st.markdown(user_input)
            
    with st.chat_message("assistant"):
        with st.spinner("Çevriliyor ve düşünülüyor..."):
            try:
                translated_input = GoogleTranslator(source='tr', target='en').translate(user_input)
            except:
                translated_input = user_input # Fallback
            
            # 2. Web Aramasi (RAG) Aktifse Context Ekle
            context_str = ""
            if use_web_search:
                try:
                    with st.spinner("Canlı veri için web aranıyor..."):
                        results = DDGS().text(translated_input, max_results=2)
                        if results:
                            context_str = "\nWeb Search Context for real-time data:\n" + "\n".join([r['body'] for r in results])
                except:
                    pass
            
            st.session_state.memory.chat_memory.add_user_message(translated_input)
            
            placeholder = st.empty()
            
            # Sistem Promptu Belirleme (Moda Gore)
            if app_mode == "Rota Oluşturucu":
                system_prompt = (
                    "You are an expert travel planner for Turkey. "
                    "Provide a detailed day-by-day itinerary based on the user request. "
                    "Format with clear Markdown headers (e.g., ## Day 1, ## Day 2), use **bold text** for place names, and use bullet points for activities to make it highly readable. "
                    "If a specific key city or place is mentioned, add [MAP:Place Name] at the very end of your response to show it on a map. "
                    f"{context_str}"
                )
            else:
                system_prompt = (
                    "You are a smart tourism guide for Turkey. "
                    "Provide helpful and accurate information. Use Markdown formatting, such as **bold text** for important places, and bullet points for lists, to make your response highly readable. Do not write a single large paragraph. "
                    "If the user asks about a specific place or where something is, add [MAP:Place Name] at the very end of your response. "
                    f"{context_str}"
                )
                
            messages = [
                SystemMessage(content=system_prompt)
            ] + st.session_state.memory.load_memory_variables({})["history"]
            
            stream_handler = SentenceTranslatorHandler(placeholder)
            llm = ChatOllama(model="llama3.2:3b", streaming=True, callbacks=[stream_handler])
            
            # Model Calisiyor
            response = llm.invoke(messages)
            
            st.session_state.memory.chat_memory.add_ai_message(response.content)
            final_turkish_text = stream_handler.full_translated_text
            
            clean_text = re.sub(r'\[MAP:(.*?)\]', '', final_turkish_text)
            
        st.session_state.ui_messages.append({"role": "assistant", "content": clean_text})
        
        # Harita Gosterimi
        show_map_if_needed(response.content)
        
        # Sesli Oku (TTS)
        if read_aloud:
            try:
                with st.spinner("Ses dosyası hazırlanıyor..."):
                    tts = gTTS(text=clean_text, lang='tr')
                    tts.save("response.mp3")
                    st.audio("response.mp3", format="audio/mp3", autoplay=True)
            except Exception as e:
                st.error("Ses oluşturulamadı.")