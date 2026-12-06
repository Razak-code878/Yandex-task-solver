import asyncio
import os
from app.collect_data.parser import open_first_task
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    login = os.getenv("LOGIN")
    password = os.getenv("PASSWORD")
    print(asyncio.run(open_first_task(login, password)))