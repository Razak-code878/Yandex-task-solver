import os
import asyncio
import aiofiles
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("API_KEY")

client = genai.Client(api_key=api_key)


async def take_bites(file_name: str) -> bytes:
    async with aiofiles.open(file_name, mode="rb") as f:
        return await f.read()


async def get_solution():
    ls = []
    for i in range(1, 7):
        response = await client.aio.models.generate_content(model="gemini-3.8-flash",
                                                            contents=[types.Part.from_bytes(
                                                                data=await take_bites(
                                                                    f"C:\\Users\\Admin\\Desktop\\yandex-task-solver\\media\\user_0_task_{i}.png"),
                                                                mime_type="image/png",
                                                            ),
                                                                "Перескажи что видишь"
                                                            ])
        ls.append(response.text)
    return ls


async def main():
    for task in enumerate(await get_solution(), start=1):
        print(f"Задача номер {task}:")
        print(task)
        print()


if __name__ == "__main__":
    asyncio.run(main(), debug=True)
