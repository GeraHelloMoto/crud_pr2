from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
from typing import List, Optional
import uvicorn

app = FastAPI()

# Разрешаем CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Инициализация БД
def init_db():
    conn = sqlite3.connect('test.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
    print(" База данных инициализирована")

init_db()

class ItemCreate(BaseModel):
    name: str
    description: Optional[str] = None

class Item(ItemCreate):
    id: int

@app.get("/")
def root():
    return {"message": "FastAPI сервис работает!", "status": "ok"}

@app.post("/items/", response_model=Item)
def create_item(item: ItemCreate):
    print(f" Получен запрос на создание: {item}")
    conn = sqlite3.connect('test.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO items (name, description) VALUES (?, ?)",
        (item.name, item.description)
    )
    conn.commit()
    item_id = cursor.lastrowid
    conn.close()
    print(f" Создан элемент с ID: {item_id}")
    return {"id": item_id, "name": item.name, "description": item.description}

@app.get("/items/", response_model=List[Item])
def read_items():
    print(" Запрос списка всех элементов")
    conn = sqlite3.connect('test.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, description FROM items")
    items = []
    for row in cursor.fetchall():
        items.append({"id": row[0], "name": row[1], "description": row[2]})
    conn.close()
    print(f" Найдено элементов: {len(items)}")
    return items

if __name__ == "__main__":
    print("=" * 50)
    print(" Запуск FastAPI сервиса")
    print(" Порт: 8000")
    print(" Документация: http://localhost:8000/docs")
    print(" Тестовый endpoint: http://localhost:8000/items/")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")