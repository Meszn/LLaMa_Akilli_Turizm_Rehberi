# Türkiye'nin Gelişmiş Akıllı Turizm Asistanı 🌍

Bu proje, **Llama 3.2 3B** modeli ve **LangChain** kullanılarak geliştirilmiş, etkileşimli ve çok yetenekli bir turizm rehberi asistanıdır. Asistan, kullanıcılardan gelen turistik soruları yanıtlar, gezi rotaları oluşturur ve güncel web verilerini (RAG) kullanarak doğru ve zengin bir deneyim sunar.

## 🚀 Özellikler

- **Çoklu Dil Çevirisi & Streaming (Gerçek Zamanlı Yazım):** Kullanıcı sorularını Türkçe alır, arka planda İngilizceye çevirerek LLM'e (Llama 3.2) iletir ve dönen İngilizce cevabı anında Türkçe'ye çevirip ekrana harf harf (streaming) basar.
- **Canlı Web Araması (RAG):** DuckDuckGo Search entegrasyonu sayesinde, hava durumu, güncel müze bilet fiyatları gibi konularda internetten anlık veri çekerek (RAG) cevap verir.
- **Sesli Etkileşim (STT & TTS):** Streamlit `audio_input` ve `SpeechRecognition` ile sesli komut alabilir. Ayrıca `gTTS` kütüphanesi ile üretilen Türkçe yanıtları sesli olarak okuyabilir.
- **Dinamik Harita Gösterimi:** Kullanıcı spesifik bir mekan veya şehir sorduğunda (örneğin "Ayasofya"), `geopy` ile koordinatlarını tespit eder ve Streamlit üzerinde interaktif harita ile konumunu gösterir.
- **Seyahat Rotası Oluşturucu Modu:** Özel prompt mühendisliği ile gün-gün ayrılmış, yapısal (Markdown) seyahat planları hazırlar.

## 🛠️ Teknolojiler ve Kütüphaneler

- **Arayüz:** [Streamlit](https://streamlit.io/)
- **LLM Entegrasyonu:** [LangChain](https://python.langchain.com/) & [Ollama](https://ollama.ai/) (`ChatOllama`)
- **Çeviri:** `deep-translator` (GoogleTranslator)
- **Ses İşleme:** `SpeechRecognition` (Sesli girdi), `gTTS` (Sesli çıktı)
- **Harita & Konum:** `geopy` (Nominatim), `pandas`
- **İnternet Araması:** `duckduckgo-search`

## 📦 Kurulum ve Çalıştırma

1. **Depoyu Klonlayın:**
   ```bash
   git clone https://github.com/Meszn/LLaMa_Akilli_Turizm_Rehberi.git
   cd LLaMa_Akilli_Turizm_Rehberi
   ```

2. **Gerekli Kütüphaneleri Yükleyin:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Ollama ve Llama 3.2 Kurulumu:**
   Sisteminizde Ollama kurulu olmalı ve `llama3.2:3b` modeli indirilmiş olmalıdır:
   ```bash
   ollama run llama3.2:3b
   ```

4. **Uygulamayı Başlatın:**
   ```bash
   streamlit run streamlit_tourist_bot_streaming.py
   ```
