import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from app.core.db import Base, engine
from app.routers import documents, query, contracts
app=FastAPI(title='Legal RAG Assistant', version='1.0.0')
app.include_router(documents.router); app.include_router(query.router); app.include_router(contracts.router)
@app.on_event('startup')
def on_startup(): Base.metadata.create_all(bind=engine)
@app.get('/health')
def health(): return {'status':'ok'}
@app.get('/', response_class=HTMLResponse)
def serve_ui():
    path = os.path.join(os.path.dirname(__file__), 'static', 'index.html')
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()
app.mount('/static', StaticFiles(directory=os.path.join(os.path.dirname(__file__), 'static')), name='static')
