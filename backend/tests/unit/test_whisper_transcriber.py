"""Whisper adapter with a fake model: no download, no faster-whisper needed."""
from types import SimpleNamespace as NS

from app.services.storage.local import LocalStorage
from app.services.transcription.whisper_local import WhisperTranscriber, whisper_segments_to_transcribe_json


def seg(text, words):
    return NS(text=text, words=[NS(word=f" {w}", start=s, end=s + 0.3, probability=0.9) for w, s in words])


SEGS = [seg(" Thoda sa ghee daalo.", [("Thoda", 1.0), ("sa", 1.4), ("ghee", 1.8), ("daalo.", 2.2)]),
        seg(" Aisa rang.", [("Aisa", 5.0), ("rang.", 5.4)])]


def test_converts_to_transcribe_json_and_segments():
    from app.services.transcription.parser import parse_transcribe_json
    t = parse_transcribe_json(whisper_segments_to_transcribe_json(SEGS, "hi"))
    assert [s.text for s in t.segments] == ["Thoda sa ghee daalo", "Aisa rang"]
    assert t.words[2].text == "ghee" and t.words[2].start == 1.8 and t.language == "hi"


def test_transcriber_uses_storage_and_model(tmp_path):
    storage = LocalStorage(tmp_path, "http://x")
    storage.put_bytes("videos/j/v.mp4", b"fake")
    calls = {}

    class FakeModel:
        def transcribe(self, path, **kw):
            calls.update(kw, path=path)
            return iter(SEGS), NS(language="hi")

    t = WhisperTranscriber(storage, "tiny", "hi", model_loader=lambda size: FakeModel(),
                           ffmpeg=NS(audio_pcm16k=lambda p: bytes(8))).transcribe("j", "videos/j/v.mp4")
    assert calls["word_timestamps"] is True and calls["language"] == "hi"
    assert len(t.segments) == 2 and len(calls["path"]) == 2  # 8 bytes -> 2 float32 samples


def test_commas_split_clauses():
    from app.services.transcription.parser import parse_transcribe_json
    one = [seg(" ghee daalo, gajar bhuno.", [("ghee", 0.0), ("daalo,", 0.4), ("gajar", 0.8), ("bhuno.", 1.2)])]
    t = parse_transcribe_json(whisper_segments_to_transcribe_json(one, "hi"))
    assert [s.text for s in t.segments] == ["ghee daalo", "gajar bhuno"]
