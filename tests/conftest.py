import json

import pytest

from habilog.config import Config, Project

EXTRACT_ANSWER = "Aquí va:\n```json\n" + json.dumps({
    "project": "streamcut",
    "title": "Clips sin silencios: recorto cada segmento por separado",
    "summary": "Arreglé los silencios entre cortes de los clips verticales.",
    "did": ["Corté cada segmento con su propio -ss"], "problems": ["Silencios en los cortes"],
    "solutions": ["concat demuxer"], "decisions": [], "results": ["0 silencios en 10 clips"],
    "learned": [], "next_steps": ["portar la censura"], "tech": ["ffmpeg", "Python"],
    "tags": ["video", "python"], "quotes": ["Un render no está listo sin verificar"],
    "sensitive": [], "questions": ["¿Cuánto tardaba antes el render?", "¿Por qué ffmpeg y no MoviePy?"],
}, ensure_ascii=False) + "\n```"


@pytest.fixture
def cfg():
    return Config(name="Alan", projects={
        "streamcut": Project("stream clipper"),
        "larvas": Project("YOLO larvae", confidential=True, private_terms=["UPAEP-Lab-7"]),
    })
