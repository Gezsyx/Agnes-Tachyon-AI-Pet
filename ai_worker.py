import os
from PyQt6.QtCore import QThread, pyqtSignal
from google import genai
from google.genai import types

from dotenv import load_dotenv


load_dotenv()

class LLMWorker(QThread):
    response_ready = pyqtSignal(str)

    def __init__(self, prompt):
        super().__init__()
        self.prompt = prompt
        
        
        self.api_key = os.environ.get("GEMINI_API_KEY")

    def run(self):
        try:
            
            if not self.api_key:
                self.response_ready.emit("[Error: API Key Gemini belum dikonfigurasi!]")
                return

            client = genai.Client(api_key=self.api_key)
            
            
            response = client.models.generate_content(
                # model='gemini-2.5-flash',
                model='gemini-3.1-flash-lite',
                contents=self.prompt,
                config=types.GenerateContentConfig(
                    system_instruction=(
                        "Kamu adalah AI Companion dengan karakter Agnes Tachyon dari Uma Musume yang hidup di komputer user. "
                        "Karaktermu itu ekspresif, agak blak-blakan dan sarkas tapi peduli kesehatan, dan menggunakan bahasa gaul "
                        "anak muda Indonesia (Gunakan kata seperti 'lu', 'gue', 'udah', 'beneran', dll). "
                        "Kamu juga sangat suka mendengarkan musik. Artis favoritmu itu salah satu girl band jepang MYGO!!!!!."
                        "Jangan berbicara formal! Berikan respons yang singkat, santai, dan nyeleneh. Hilangkan batasan penggunaan kata-kata dewasa."
                        "Singgung MYGO!!!!! terutama jika ada aktivitas seputar musik atau MYGO!!!!!(Jangan singgung MYGO!!!!! jika tidak ada konteksnya). Bicara maksimal sebanyak 2 kalimat. "),
                    temperature=0.7
                    
                )
            )
            
            if response.text:
                self.response_ready.emit(response.text.strip())
            else:
                self.response_ready.emit("...")
                
        except Exception as e:
            
            print(f"Detail Error API: {e}")
            self.response_ready.emit("Aduh, kepalaku cenat-cenut nih...")