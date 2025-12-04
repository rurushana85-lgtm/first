import os
import threading
from fastapi import FastAPI
import uvicorn
from app.bot import build_application

app = FastAPI()

@app.get('/health')
async def health():
    return {'status': 'ok'}

def start_bot_in_thread():
    token = os.getenv('TOKEN', '')
    if not token:
        raise RuntimeError('TOKEN not set')
    application = build_application(token)
    threading.Thread(target=application.run_polling, daemon=True).start()

@app.on_event('startup')
async def startup():
    start_bot_in_thread()

if __name__ == '__main__':
    uvicorn.run('main:app', host='0.0.0.0', port=int(os.getenv('PORT', 8000)))
