from rezon.workflows.cache import load_cache
from rezon.workflows.sync import load_storage


async def prepare_runtime():
    await load_storage()
    await load_cache()
