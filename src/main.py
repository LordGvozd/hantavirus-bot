import asyncio

from bot import broadcast_updates, run_bot

BROADCAST_PERIOD = 1


async def periodic_broadcast():
    await asyncio.sleep(10)
    while True:
        await broadcast_updates()
        await asyncio.sleep(BROADCAST_PERIOD * 60)


async def main():
    asyncio.create_task(periodic_broadcast())
    print("Task created")
    await run_bot()


if __name__ == "__main__":
    asyncio.run(main())
