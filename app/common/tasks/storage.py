from app.common.services import StorageService


async def delete_media_from_storage_task(storage_key: str) -> None:
    try:
        await StorageService.delete_product_media(storage_key)
    except Exception as e:
        print(f"Failed to delete media {storage_key} from storage: {e}")
