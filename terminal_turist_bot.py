"""
problem tanimi: kullanicilar yazili olarak soru soracak gercek zamanli ve dogal sekilde cevap verecek 
    - akilli turizm asistan botu
    - Türkiye özelinde: tarihi yerler, kültürel etkinlikler, yemekler, ulaşım ...
    - llama 3.2 3b parametreli model kullanilacak ve steamlit ile arayuz olusturulacak


model tanitimi: LLaMA  (large language model meta ai) 3.2 3b parametreli model kullanilacak
    - 3.2 versiyonu: daha iyi performans, daha az kaynak kullanımı, daha hızlı yanıt süreleri
    - 3b parametre: orta ölçekli model, iyi performans ve kaynak kullanımı dengesi 
    - acik kaynaklı ve topluluk tarafından desteklenen bir model
    - modüler:1B, 3B, 7B, 13B, 70B parametreli versiyonlar mevcut
    - lokal olarak çalıştırılabilir, bulut tabanlı hizmetlere ihtiyaç duymaz


"""
#import libraries
from langchain_ollama import ChatOllama # llama 3.2 3b parametreli modeli kullanmak icin
from langchain_core.messages import HumanMessage, SystemMessage # kullanicinin mesajlarini temsil eder
from langchain_classic.memory import ConversationBufferMemory # konusma hafizasi eklemek icin


# llama 3.2 3b parametreli modeli yükle
llm  = ChatOllama(model="llama3.2:3b") # model adini belirtelim

# hafiza ekleyelim
memory = ConversationBufferMemory(return_messages=True) # konusma hafizasi ekleyelim

# Welcome mesajı
print("Merhaba! Ben Türkiye'nin akıllı turizm asistanıyım. Sorularınızı bana yazabilirsiniz.")
print("Size gezilecek yerler, kültürel etkinlikler, yemekler ve ulaşım hakkında bilgi verebilirim.")


#terminal uzerinden llama ile konusma
while True:
    user_input = input("Soru: ") # kullanicidan soru alalim
    if user_input.lower() in ["exit", "quit"]: # cikis komutu
        print("Görüşmek üzere! İyi günler dilerim.")
        break
    
    # kullanicinin mesajini hafizaya ekleyelim
    memory.chat_memory.add_user_message(user_input) # kullanicinin mesajini hafizaya ekleyelim
    
    #model icin gerekli mesajlari hazirlayalim
    messages = [
        SystemMessage(content="Sen akıllı turizm rehberisin."
                    "Kullanıcılara gezilecek yerler, kültürel etkinlikler, yemekler , ulaşım ve tatil önerileri hakkında bilgi veriyorsun.")
    ] + memory.load_memory_variables({})["history"] + [HumanMessage(content=user_input)] # hafizadan konusma gecmisini alalim

    # modelden cevap alalim
    response = llm.invoke(messages) # modelden cevap alalim

    #modelin cevabini hafizaya ekleyelim
    memory.chat_memory.add_ai_message(response.content) # modelin cevabini hafizaya ekleyelim

    #modelin cevabini yazdiralim
    print(f"Rehber: {response.content}") # modelin cevabini yazdiralim