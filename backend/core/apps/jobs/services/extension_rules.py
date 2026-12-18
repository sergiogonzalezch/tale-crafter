from apps.common.models.text_category import TextCategory

from .ports import TextExtension

_ALLOWED = {
    TextCategory.BACKSTORY: set(TextExtension),
    TextCategory.APPEARANCE: {TextExtension.SHORT},
    TextCategory.SCENE: {TextExtension.MEDIUM, TextExtension.LONG},
    TextCategory.LORE: set(TextExtension),
}


def is_extension_allowed(*, category: str, extension: str) -> bool:
    """Single place that decides which lengths a text category admits (BR-028)."""
    return extension in _ALLOWED.get(category, set())
