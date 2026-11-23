> **Ejemplo ilustrativo** del formato de una entrada. Los datos son de muestra, no de una grabación real.

# Clips sin silencios: cada segmento se corta por separado

**Fecha:** 2026-11-22 · **Proyecto:** streamcut · **Tech:** Python, ffmpeg, faster-whisper

Los clips verticales tenían silencios y saltos en los cortes. Descubrí que el problema era usar varios -ss en un mismo filtergraph; ahora cada segmento se corta por separado y se une con el concat demuxer.

## Qué hice
- Reescribí el corte de segmentos de streamcut
- Agregué una verificación automática de silencios después de cada render

## Problemas
- Silencios y saltos de audio en los cortes
- El video quedaba más largo que el audio

## Cómo lo resolví
- Un -ss de entrada por segmento + concat demuxer
- trim=duration en video y -t en la salida

## Decisiones
- ffmpeg directo en lugar de MoviePy: más control y mucho más rápido en una máquina de 4 GB

## Resultados
- 0 silencios detectados en los 7 clips del último stream

## Aprendí
- Un render no está listo hasta que se verifica

## Siguiente
- Portar la censura (blur) al paquete

## Frases para reutilizar
- “Un render no está listo hasta que se verifica.”

## Preguntas del reportero
- **¿Cuánto tiempo te ahorra esto por stream?**
  (tu respuesta aquí)
- **¿Quién más podría usarlo?**
  _(sin responder: `habilog ask 2026-11-22-streamcut-clips-sin-silencios`)_

#python #video #opensource #ffmpeg

<details><summary>Transcripción</summary>

[00:00] Hoy arreglé los silencios de streamcut…

</details>
