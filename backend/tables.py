# # import asyncio
# # from app.models.database import Base, engine
# # from app.models import user, analysis   # 👈 models ko import karna zaroori hai

# # async def create_tables():
# #     async with engine.begin() as conn:
# #         await conn.run_sync(Base.metadata.create_all)
# #     print("All tables created!")

# # if __name__ == "__main__":
# #     asyncio.run(create_tables())








# import asyncio
# from app.models.database import Base, engine
# from app.models import user, analysis  # 👈 make sure all your models are imported
# from app.models.recuiter import JobDescription
# async def create_tables():
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     print("All tables created!")

# if __name__ == "__main__":
#     asyncio.run(create_tables())

# # create_tables.py


# async def init_db():
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)

# import asyncio
# asyncio.run(init_db())



# create_tables.py
import asyncio
from app.models.database import Base, engine
from app.models import user, analysis  # make sure all your models are imported
from app.models.recuiter import JobDescription  # import any other models if needed

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("All tables created!")

if __name__ == "__main__":
    # Safe way to run asyncio on Windows
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    loop.run_until_complete(init_db())
