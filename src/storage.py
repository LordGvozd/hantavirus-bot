import asyncio
import json
import aiofiles
from pathlib import Path
import msgspec

user_file_lock = asyncio.Lock()
virus_file_lock = asyncio.Lock()


async def load_json(path: Path) -> dict | list:
    try:
        async with aiofiles.open(path, "r") as file:
            return json.loads(await file.read())
    except FileNotFoundError:
        return {}


async def save_json(path: Path, data: dict | list) -> None:
    async with aiofiles.open(path, "w") as file:
        await file.write(json.dumps(data, indent=2, ensure_ascii=False))


class UserStruct(msgspec.Struct):
    tg_id: int
    is_admin: bool


class UserStorage:
    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path

    async def get_all_users(self) -> list[UserStruct]:
        print("get all users")
        async with user_file_lock:
            users = await load_json(self._file_path)

            if not users:
                return []

            return [UserStruct(**u) for u in users]

    async def get_admins(self) -> list[UserStruct]:
        users = await self.get_all_users()
        return [u for u in users if u.is_admin]

    async def add_user(self, user: UserStruct) -> None:
        print("added user")
        users = await self.get_all_users()
        async with user_file_lock:
            users.append(user)

            data = [{"tg_id": u.tg_id, "is_admin": u.is_admin} for u in users]

            await save_json(self._file_path, data)


class VirusDataStruct(msgspec.Struct):
    cases: int = 0
    deaths: int = 0
    countries: int = 0
    locations: int = 0


class VirusDataStorage:
    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path

    async def get_last_virus_data(self) -> VirusDataStruct:
        async with virus_file_lock:
            virus_data = await load_json(self._file_path)

            if not virus_data:
                return VirusDataStruct()

            if isinstance(virus_data, list):
                raise RuntimeError("Virus data should be dict")

            return VirusDataStruct(**virus_data)

    async def update_virus_data(self, updated_data: VirusDataStruct) -> None:
        async with virus_file_lock:
            data = {
                "cases": updated_data.cases,
                "deaths": updated_data.deaths,
                "countries": updated_data.countries,
                "locations": updated_data.locations,
            }
            await save_json(self._file_path, data)
