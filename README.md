# Electronic Diary

School management system with FastAPI.

## Installation

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Setup

Create the first admin user:
```bash
python create_admin.py
```

## Running

```bash
uvicorn app.main:app --reload
```

API docs available at http://localhost:8000/docs

## Testing

You can test the API in Postman with the collection in /postman/Electronic_Diary_Demo.postman_collection.json