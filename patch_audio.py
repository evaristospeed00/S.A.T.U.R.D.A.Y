import re

with open("main.py", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Replace imports
content = content.replace("import pyaudio", "import sounddevice as sd")
content = content.replace("FORMAT = pyaudio.paInt16 if pyaudio else \"int16\"", "FORMAT = 'int16'")
content = content.replace("pya = pyaudio.PyAudio() if pyaudio else None", "")

# 2. Replace _listen_audio
listen_old = """    async def _listen_audio(self):
        print("[JARVIS] 🎤 Mic started")
        stream = await asyncio.to_thread(
            pya.open,
            format=FORMAT,
            channels=CHANNELS,
            rate=SEND_SAMPLE_RATE,
            input=True,
            frames_per_buffer=CHUNK_SIZE,
        )
        try:
            while True:
                data = await asyncio.to_thread(
                    stream.read, CHUNK_SIZE, exception_on_overflow=False
                )
                await self.out_queue.put({"data": data, "mime_type": "audio/pcm"})
        except Exception as e:
            print(f"[JARVIS] ❌ Mic error: {e}")
            raise
        finally:
            stream.close()"""

listen_new = """    async def _listen_audio(self):
        print("[JARVIS] 🎤 Mic started (sounddevice)")
        try:
            stream = sd.RawInputStream(
                samplerate=SEND_SAMPLE_RATE,
                blocksize=CHUNK_SIZE,
                channels=CHANNELS,
                dtype="int16",
            )
            stream.start()
            while True:
                data, _ = await asyncio.to_thread(stream.read, CHUNK_SIZE)
                await self.out_queue.put({"data": bytes(data), "mime_type": "audio/pcm"})
        except Exception as e:
            print(f"[JARVIS] ❌ Mic error: {e}")
            raise
        finally:
            if 'stream' in locals():
                stream.stop()
                stream.close()"""

content = content.replace(listen_old, listen_new)

# 3. Replace _play_audio
play_old = """    async def _play_audio(self):
        print("[JARVIS] 🔊 Play started")
        stream = await asyncio.to_thread(
            pya.open,
            format=FORMAT,
            channels=CHANNELS,
            rate=RECEIVE_SAMPLE_RATE,
            output=True,
        )
        try:
            while True:
                chunk = await self.audio_in_queue.get()
                await asyncio.to_thread(stream.write, chunk)
        except Exception as e:
            print(f"[JARVIS] ❌ Play error: {e}")
            raise
        finally:
            stream.close()"""

play_new = """    async def _play_audio(self):
        print("[JARVIS] 🔊 Play started (sounddevice)")
        try:
            stream = sd.RawOutputStream(
                samplerate=RECEIVE_SAMPLE_RATE,
                blocksize=CHUNK_SIZE,
                channels=CHANNELS,
                dtype="int16",
            )
            stream.start()
            while True:
                chunk = await self.audio_in_queue.get()
                await asyncio.to_thread(stream.write, chunk)
        except Exception as e:
            print(f"[JARVIS] ❌ Play error: {e}")
            raise
        finally:
            if 'stream' in locals():
                stream.stop()
                stream.close()"""

content = content.replace(play_old, play_new)

with open("main.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Patched main.py to use sounddevice instead of pyaudio.")
