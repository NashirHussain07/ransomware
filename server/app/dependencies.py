from functools import lru_cache

from server.app.config import settings
from server.app.services.alert_store import AlertStore
from server.app.services.containment_service import ContainmentService
from server.app.services.inference_service import InferenceService
from server.app.services.model_registry import ModelRegistry


@lru_cache(maxsize=1)
def get_model_registry() -> ModelRegistry:
    registry = ModelRegistry(model_dir=settings.model_dir)
    registry.load()
    return registry


@lru_cache(maxsize=1)
def get_inference_service() -> InferenceService:
    return InferenceService(models=get_model_registry())


@lru_cache(maxsize=1)
def get_alert_store() -> AlertStore:
    return AlertStore(file_path=settings.alerts_file)


@lru_cache(maxsize=1)
def get_containment_service() -> ContainmentService:
    return ContainmentService()
