from apps.common.models.text_category import TextCategory
from apps.entities.models import Entity

_EXCLUDED = {
    Entity.Type.LOCATION: {TextCategory.BACKSTORY},
    Entity.Type.ITEM: {TextCategory.SCENE},
}


def is_allowed(*, entity_type: str, category: str) -> bool:
    """Single place that decides which text categories an entity type admits."""
    return category in TextCategory.values and category not in _EXCLUDED.get(entity_type, set())
