import os

def rewrite_main():
    filepath = r"c:\Users\Ephem\Mark-XXX\main.py"
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # We want to replace the JarvisLive class and everything below it
    # Find the start of JarvisLive
    start_idx = -1
    for i, line in enumerate(lines):
        if line.startswith("class JarvisLive:"):
            start_idx = i
            break
            
    if start_idx == -1:
        print("Could not find JarvisLive")
        return
        
    new_jarvis_live = """class JarvisLive:
    def __init__(self, ui):
        self.ui = ui
        self.audio_enabled = True
        self._greeted = False
        import pyttsx3
        self.engine = pyttsx3.init()
        # Ensure we have a decent voice
        voices = self.engine.getProperty('voices')
        for v in voices:
            if "Zira" in v.name or "Hazel" in v.name:
                self.engine.setProperty('voice', v.id)
                break
        
        from core.ollama_client import OllamaClient
        self.client = OllamaClient()

    def speak(self, text: str):
        if not text: return
        self.ui.start_speaking()
        self.ui.write_log(f"{ASSISTANT_NAME}: {text}")
        print(f"[JARVIS] 🔊 {text}")
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            print(f"[JARVIS] TTS Error: {e}")
        self.ui.stop_speaking()

    async def run(self):
        import asyncio
        import speech_recognition as sr
        
        self.ui.set_connecting()
        print("[JARVIS] ✅ Connected to Ollama.")
        self.ui.write_log(f"{ASSISTANT_NAME} is online.")
        
        await asyncio.sleep(1)
        greeting = _build_greeting()
        self.speak(greeting)

        recognizer = sr.Recognizer()
        
        while True:
            self.ui.set_listening()
            with sr.Microphone() as source:
                print("[JARVIS] 🎤 Listening...")
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                try:
                    audio = await asyncio.to_thread(recognizer.listen, source, timeout=5, phrase_time_limit=15)
                except sr.WaitTimeoutError:
                    continue
                except Exception as e:
                    print(f"Mic error: {e}")
                    await asyncio.sleep(1)
                    continue
                    
            try:
                self.ui.set_status("PROCESSING")
                text = await asyncio.to_thread(recognizer.recognize_google, audio)
                print(f"[USER] {text}")
                self.ui.write_log(f"You: {text}")
                
                # Check for memory update
                import threading
                threading.Thread(
                    target=_update_memory_async,
                    args=(text, ""),
                    daemon=True
                ).start()
                
                # Send to Ollama
                response = await asyncio.to_thread(self.client.generate_content, text, _load_system_prompt())
                reply = response.text
                
                # For this implementation, we assume the planner handles tool logic, 
                # but if the user wants direct chat, we just speak the reply.
                self.speak(reply)
                
            except sr.UnknownValueError:
                pass
            except sr.RequestError as e:
                print(f"Could not request results; {e}")
            except Exception as e:
                print(f"Error: {e}")

def main():
    ui = JarvisUI("face.png")

    def runner():
        # ui.wait_for_api_key() # Removed to skip API key check
        
        jarvis = JarvisLive(ui)
        import asyncio
        try:
            asyncio.run(jarvis.run())
        except KeyboardInterrupt:
            print("\\n🔴 Shutting down...")

    import threading
    threading.Thread(target=runner, daemon=True).start()
    ui.root.mainloop()

if __name__ == "__main__":
    main()
"""
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.writelines(lines[:start_idx])
        f.write(new_jarvis_live)
        
    print("Rewrote main.py to use Ollama + SpeechRecognition + pyttsx3.")

rewrite_main()
