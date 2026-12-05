"""Offline English-to-Arabic translation with Argos Translate."""
from __future__ import annotations


def install_english_arabic() -> None:
    import argostranslate.package

    argostranslate.package.update_package_index()
    packages = argostranslate.package.get_available_packages()
    match = next(
        (p for p in packages if p.from_code == "en" and p.to_code == "ar"),
        None,
    )
    if match is None:
        raise RuntimeError("The English-to-Arabic Argos package is not available.")
    argostranslate.package.install_from_path(match.download())


def translate_english_to_arabic(text: str) -> str:
    cleaned = " ".join(text.split())
    if not cleaned:
        return ""
    import argostranslate.translate

    result = argostranslate.translate.translate(cleaned, "en", "ar")
    return result.strip()
