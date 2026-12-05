def test_core_modules_import():
    from core.capture import CaptureDevice, discover_devices
    from core.ocr import read_english_text
    from core.translator import translate_english_to_arabic

    assert CaptureDevice is not None
    assert callable(discover_devices)
    assert callable(read_english_text)
    assert callable(translate_english_to_arabic)
