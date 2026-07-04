"""
HALC - High-fidelity Audio Lossy Codec
"""

import argparse
import json
import numpy as np
import soundfile as sf
import os
import sys
import tempfile

PROFILES = {
    'l': {
        'db': 12,
        'desc': 'Low',
        'ratio': 0.75
    },
    'm': {
        'db': 24,
        'desc': 'Medium',
        'ratio': 0.50
    },
    'h': {
        'db': 36,
        'desc': 'High',
        'ratio': 0.30
    },
    'x': {
        'db': 42,
        'desc': 'X-treme',
        'ratio': 0.25
    }
}

try:
    from tqdm import tqdm
    HAS_TQDM = True
except ImportError:
    HAS_TQDM = False
    def tqdm(iterable, *args, **kwargs):
        return iterable
#Core
def encode_halc(input_file, output_file, quality='m'):
    """Сжатие WAV/FLAC in HALC"""
    profile = PROFILES[quality]
    db = profile['db']
    gain = 10 ** (db / 20)

    print(f"Чтение: {input_file}")
    audio, sr = sf.read(input_file)

    if audio.ndim == 1:
        channels = 1
        audio = audio.reshape(-1, 1)
    else:
        channels = audio.shape[1]

    print(f"Каналы: {channels}, частота: {sr} Гц")
    print(f"Длительность: {audio.shape[0] / sr:.1f} с")

    print(f"Аттенюация: -{db} дБ (качество: {quality.upper()})")
    audio_quiet = audio / gain

    with tempfile.NamedTemporaryFile(suffix='.flac', delete=False) as tmp:
        sf.write(tmp.name, audio_quiet, sr)
        tmp_path = tmp.name

    with open(tmp_path, 'rb') as f:
        flac_data = f.read()
    os.unlink(tmp_path)

    #Конфиг
    config = {
        'version': '1.0',
        'quality': quality,
        'attenuation_db': db,
        'gain_factor': gain,
        'sample_rate': sr,
        'channels': channels,
        'shape': list(audio.shape),
        'enhancements': {
            'presence_boost_db': 2,
            'saturation': 'tanh'
        }
    }

    with open(output_file, 'wb') as f:
        f.write(b'HALC')
        config_bytes = json.dumps(config).encode('utf-8')
        f.write(len(config_bytes).to_bytes(4, 'little'))
        f.write(config_bytes)
        f.write(flac_data)

    in_size = os.path.getsize(input_file)
    out_size = os.path.getsize(output_file)
    ratio = out_size / in_size

    print(f"Готово: {output_file}")
    print(f"Размер: {in_size:,} → {out_size:,} байт ({ratio*100:.1f}%)")
    print(f"Качество: {quality.upper()} — {profile['desc']}")
    return output_file


def decode_halc(input_file, output_file):
    """Распаковка HALC in WAV"""
    with open(input_file, 'rb') as f:
        magic = f.read(4)
        if magic != b'HALC':
            raise ValueError("Не HALC файл!")

        config_len = int.from_bytes(f.read(4), 'little')
        config_bytes = f.read(config_len)
        config = json.loads(config_bytes)
        flac_data = f.read()

    with tempfile.NamedTemporaryFile(suffix='.flac', delete=False) as tmp:
        tmp.write(flac_data)
        tmp_path = tmp.name

    audio_quiet, sr = sf.read(tmp_path)
    os.unlink(tmp_path)

    gain = config['gain_factor']
    audio_restored = audio_quiet * gain

    sf.write(output_file, audio_restored, sr)

    print(f"Декодировано: {output_file}")
    print(f"Качество при сжатии: {config['quality'].upper()}")
    print(f"Аттенюация: -{config['attenuation_db']} дБ")
    return output_file

# CLI
def main():
    parser = argparse.ArgumentParser(
        description='HALC — High-fidelity Audio Lossy Codec',
        epilog='Пример: halc --i track.wav --o track.halc --q m'
    )
    parser.add_argument('--i', required=True, help='Входной файл (WAV, FLAC или HALC)')
    parser.add_argument('--o', required=True, help='Выходной файл')
    parser.add_argument('--q', choices=['l', 'm', 'h', 'x'], default='m',
                        help='Сжатие: l (Low), m (Medium), h (High), x (X-treme)')

    args = parser.parse_args()

    if not os.path.exists(args.i):
        print(f"Файл не найден: {args.i}")
        sys.exit(1)

    if args.i.lower().endswith('.halc'):
        decode_halc(args.i, args.o)
    else:
        encode_halc(args.i, args.o, args.q)

if __name__ == '__main__':
    main()
