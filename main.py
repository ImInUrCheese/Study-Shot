import moondream as md
from dotenv import load_dotenv
from mss import MSS
import os
from PIL import Image
import threading
import queue
import time

load_dotenv()

md_key = os.environ["md"]

class Screenshot:
    def __init__(self, frame_queue: queue.Queue, interval = 3.0):
        self.interval = interval
        self._thread = None
        self._stop_event = threading.Event()
        self.frame_queue = frame_queue
    
    def _capture_loop(self):
        with MSS() as sct:
            monitors = sct.monitors[1:]
            while not self._stop_event.is_set():
                imgs = []
                for monitor in monitors:
                    sct_img = sct.grab(monitor)
                    imgs.append(Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX"))
                try:
                    self.frame_queue.put_nowait(imgs)
                except queue.Full:
                    try:
                        self.frame_queue.get_nowait()
                    except queue.Empty:
                        pass
                    self.frame_queue.put_nowait(imgs)
                    
                self._stop_event.wait(timeout=self.interval)
    
    def start(self):
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()
        
    def stop(self, timeout = 5.0):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=timeout)


class AnalyzeSct:
    def __init__(self, model, frame_queue: queue.Queue):
        self.frame_queue = frame_queue
        self.model = model
        self._stop_event = threading.Event()
        self._thread = None
    
    def analyze(self):
        while not self._stop_event.is_set():
            try:
                image = self.frame_queue.get(timeout = 0.5)
            except queue.Empty:
                continue
            
            prompt = ("Look at this screenshot. Reply with one word: STUDYING if the user "
                "is doing schoolwork, reading educational material, coding for learning, "
                "or watching educational content. Otherwise reply NOT_STUDYING.")
            response = []
            for img in image:
                answer = self.model.query(img, prompt)["answer"].strip().upper()
                response.append(answer)
            
            is_studying = all(v.startswith("STUDYING") for v in response)
            print(f"Answer: {response} -> studying = {is_studying}")
            
    def start(self):
        self._stop_event.clear()
        self._thread = threading.Thread(target= self.analyze, daemon = True)
        self._thread.start()
        
    def stop(self, timeout= 10.0):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout= timeout)

def main():
    frame_queue = queue.Queue(maxsize=1)
    model = md.vl(api_key = md_key)
    
    capturer = Screenshot(frame_queue, interval = 5.0)
    analyzer = AnalyzeSct(model, frame_queue)
    
    capturer.start()
    analyzer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stop")
    finally:
        capturer.stop()
        analyzer.stop()
    
    
if __name__ == "__main__":
    main()