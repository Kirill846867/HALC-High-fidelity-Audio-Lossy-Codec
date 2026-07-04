# HALC: High-fidelity-Audio-Lossy-Codec
Lossy-кодек для сжатия аудио с хорошим качеством

Режими сжатия:
LOW - минимальное сжатие с максимальным качеством
Medium - Среднее сжатие с отличным качеством
High - Высокое сжатие с хорошим качеством
X-treme - Максимальное сжатие с неплохим качеством

При режимах High и X-treme могут слышны быть тихие шумы!

Использование:
L - Low
M - Medium
H - Hiqh
x - X-treme
--q - Режимы сжатия
--i - Входной файл (wav/flac/halc)
--o - Выходной файл (wav/flac/halc)

Пример:
Кодирование
```bash
halc.exe --i input.flac --o output.halc --q m
```
Декодирование
```bash
halc.exe --i input.halc --o output.flac
```
