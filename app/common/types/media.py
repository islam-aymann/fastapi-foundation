from enum import StrEnum


class MediaType(StrEnum):
    IMAGE = "image"
    VIDEO = "video"
    MODEL_3D = "model_3d"
    EXTERNAL_VIDEO = "external_video"

    @property
    def is_image(self) -> bool:
        return self == MediaType.IMAGE

    @property
    def is_video(self) -> bool:
        return self in {MediaType.VIDEO, MediaType.EXTERNAL_VIDEO}

    @property
    def is_model_3d(self) -> bool:
        return self == MediaType.MODEL_3D
