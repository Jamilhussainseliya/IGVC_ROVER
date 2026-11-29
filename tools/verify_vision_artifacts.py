"""Decode local images/videos referenced by a run report; never open devices."""
import argparse
import hashlib
import json
from pathlib import Path

import cv2


ROOT = Path(__file__).resolve().parents[1]


def local_artifact(raw):
    path = Path(raw).resolve()
    if not path.is_relative_to(ROOT / 'data') or not path.is_file():
        raise ValueError(f'Not an existing local data artifact: {path}')
    return path


def verify_report(path):
    report = json.loads(path.read_text(encoding='utf-8'))
    results = []
    for raw in report.get('captures', []):
        image_path = local_artifact(raw)
        image = cv2.imread(str(image_path))
        metadata = json.loads(image_path.with_suffix('.json').read_text(encoding='utf-8'))
        shape = [image.shape[1], image.shape[0]] if image is not None else None
        valid = shape == [metadata['width'], metadata['height']] and metadata['motor_output'] == 'DISABLED'
        results.append({'kind': 'image', 'path': str(image_path.relative_to(ROOT)),
                        'resolution': shape, 'evidence_class': metadata.get('evidence_class'),
                        'sha256': hashlib.sha256(image_path.read_bytes()).hexdigest(),
                        'status': 'PASS' if valid else 'FAIL'})
    for raw in report.get('recordings', []):
        video_path = local_artifact(raw)
        records = [json.loads(line) for line in video_path.with_suffix('.frames.jsonl').read_text(encoding='utf-8').splitlines()]
        capture = cv2.VideoCapture(str(video_path))
        count = 0
        resolutions = set()
        encoded_fps = None
        try:
            if not capture.isOpened():
                raise ValueError(f'Cannot decode {video_path}')
            encoded_fps = capture.get(cv2.CAP_PROP_FPS)
            while True:
                ok, image = capture.read()
                if not ok:
                    break
                count += 1
                resolutions.add((image.shape[1], image.shape[0]))
        finally:
            capture.release()
        expected_sizes = {(item['width'], item['height']) for item in records}
        valid = (count == len(records) and count > 0 and resolutions == expected_sizes
                 and all(item['motor_output'] == 'DISABLED' for item in records))
        results.append({'kind': 'video', 'path': str(video_path.relative_to(ROOT)),
                        'decoded_frames': count, 'sidecar_frames': len(records),
                        'resolutions': sorted(resolutions), 'encoded_fps': encoded_fps,
                        'evidence_classes': sorted({item.get('evidence_class', 'UNKNOWN') for item in records}),
                        'sha256': hashlib.sha256(video_path.read_bytes()).hexdigest(),
                        'resources_released': True, 'status': 'PASS' if valid else 'FAIL'})
    return {'run_report': str(path.relative_to(ROOT)), 'artifacts': results,
            'status': 'PASS' if results and all(item['status'] == 'PASS' for item in results) else 'FAIL'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reports', nargs='+', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT) or output.exists():
        parser.error('output must be a new workspace path')
    results = [verify_report(path.resolve()) for path in args.reports]
    report = {'schema_version': 1, 'verification': 'LOCAL_ARTIFACT_DECODE',
              'status': 'PASS' if all(item['status'] == 'PASS' for item in results) else 'FAIL',
              'reports': results}
    with output.open('x', encoding='utf-8') as handle:
        json.dump(report, handle, indent=2)
        handle.write('\n')
    print(json.dumps(report, indent=2))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
