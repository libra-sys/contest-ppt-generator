"""Check project full-slide evidence before PPT semantic slicing. Not a visual judge."""
import argparse
import json
from pathlib import Path


def check(manifest):
    manifest = Path(manifest)
    d = json.loads(manifest.read_text(encoding='utf-8-sig'))
    errors = []
    if not d.get('project_id'):
        errors.append('project_id is required')
    n = d.get('slide_count')
    if type(n) is not int or n < 1:
        return ['slide_count must be a positive integer']
    policy = d.get('review_policy')
    if policy not in ('user_approval', 'user_authorized_self_review'):
        errors.append('review_policy is invalid')
    if not str(d.get('authorization', '')).strip():
        errors.append('record the current user instruction in authorization')
    pages = d.get('pages', [])
    if not isinstance(pages, list):
        return errors + ['pages must be an array']
    ids = [p.get('slide') for p in pages]
    if sorted(str(i) for i in ids) != sorted(str(i) for i in range(1, n + 1)):
        errors.append('one complete visual is required for every planned slide')
    seen = set()
    for p in pages:
        label = f"slide {p.get('slide')}"
        if p.get('kind') != 'full_slide_visual':
            errors.append(label + ': concept assets/reference images are not full-slide visuals')
        if p.get('project_id') != d.get('project_id'):
            errors.append(label + ': visual belongs to another project')
        path = (manifest.parent / p.get('path', '')).resolve()
        if not path.is_file():
            errors.append(label + ': visual file is missing')
        else:
            try:
                from PIL import Image
                with Image.open(path) as im:
                    im.verify()
            except Exception as e:
                errors.append(label + ': invalid image: ' + str(e))
        if path in seen:
            errors.append(label + ': reuses another slide visual file')
        seen.add(path)
        expected = 'approved' if policy == 'user_approval' else 'self_reviewed'
        if p.get('status') != expected or not str(p.get('review_note', '')).strip():
            errors.append(label + ': review status/note is missing')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    errors = check(args.manifest)
    print(json.dumps({'ready_for_slicing': not errors, 'errors': errors}, ensure_ascii=False, indent=2))
    raise SystemExit(1 if errors else 0)


if __name__ == '__main__':
    main()
