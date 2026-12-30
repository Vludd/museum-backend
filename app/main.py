import uvicorn
from app.config import settings

if __name__ == '__main__':
    uvicorn.run("app:app", host="127.0.0.1", port=1880, reload=settings.debug)
