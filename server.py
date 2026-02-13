import os
import shutil
import uuid
import uvicorn
import base64
import time
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from gradio_client import Client, handle_file
from PIL import Image, ImageDraw

# --- 🛠️ 1. ASSET SYSTEM ---
STATIC_DIR = "static"
DRESS_DIR = os.path.join(STATIC_DIR, "dresses")
os.makedirs(DRESS_DIR, exist_ok=True)

print("⚙️ STARTUP: Syncing Inventory...")

# MAPPING: Target File in Static Folder <--- Source File in Root
# We map your 'personal.png' to be the first dress.
FILE_MAP = {
    "dress1.png": "personal.png",   # Slot 1: Your custom black dress
    "dress2.jpg": "dress.jpg",      # Slot 2
    "dress3.jpg": "amazon.jpg",     # Slot 3
    "dress4.jpg": "pass.jpg"        # Slot 4
}

for system_name, user_file in FILE_MAP.items():
    dest = os.path.join(DRESS_DIR, system_name)

    # 1. Check if user provided the file
    if os.path.exists(user_file):
        try:
            # Convert everything to RGB (fixes PNG transparency issues) and save
            img = Image.open(user_file).convert("RGB")
            # If it's a PNG source but saving as JPG, change extension in logic if needed,
            # but here we keep system_name extension.
            img.save(dest)
            print(f"   ✅ Loaded: {user_file} -> {system_name}")
        except Exception as e:
            print(f"      ❌ Error loading {user_file}: {e}")

    # 2. If missing, create placeholder
    elif not os.path.exists(dest):
        print(f"   ⚠️ MISSING: '{user_file}'. Please add this file.")
        img = Image.new('RGB', (768, 1024), color='#ffcccc')
        d = ImageDraw.Draw(img)
        d.text((50, 500), f"MISSING FILE:\n{user_file}", fill="red")
        img.save(dest)

# --- 🚀 2. AI SERVER ---
app = FastAPI()
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Use the best engine
ENGINE = "yisol/IDM-VTON"

@app.get("/")
def serve_ui():
    with open("index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read(), status_code=200)

@app.post("/try-on")
async def try_on(human_file: UploadFile = File(...), dress_name: str = Form(...)):
    request_id = str(uuid.uuid4())
    print(f"\n🚀 Request [{request_id}]: Try-On starting...")

    human_path = f"temp_human_{request_id}.jpg"
    dress_path = os.path.join(DRESS_DIR, dress_name)

    if not os.path.exists(dress_path):
        return {"status": "error", "message": "Dress file missing."}

    try:
        with open(human_path, "wb") as f: shutil.copyfileobj(human_file.file, f)

        # Optimize User Image
        with Image.open(human_path) as img:
            img = img.convert("RGB")
            img.thumbnail((768, 1024))
            img.save(human_path, quality=95)

        success = False
        result_path = None

        client = Client(ENGINE)

        # RETRY LOOP (Persistence)
        for attempt in range(1, 10):
            print(f"   ⏳ Attempt {attempt}/10: Connecting to GPU...")
            try:
                result = client.predict(
                    {"background": handle_file(human_path), "layers": [], "composite": None},
                    handle_file(dress_path),
                    "dress", True, True, 30, 42,
                    api_name="/tryon"
                )

                if result and len(result) > 0:
                    result_path = result[0]
                    if os.path.exists(result_path):
                        print(f"   ✅ SUCCESS! Image Generated.")
                        success = True
                        break
            except Exception as e:
                print(f"      ⚠️ Busy. Waiting 5s...")
                time.sleep(5)
                continue

        if not success:
            return {"status": "error", "message": "Server Busy. Please try again in 1 minute."}

        with open(result_path, "rb") as img_file:
            b64 = base64.b64encode(img_file.read()).decode('utf-8')
        return {"status": "success", "image": f"data:image/jpeg;base64,{b64}"}

    finally:
        if os.path.exists(human_path): os.remove(human_path)

if __name__ == "__main__":
    print("🛒 Amazon Prototype Live at http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)