import copy
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from visual_gate import check


class VisualGateTests(unittest.TestCase):
    def test_evidence_boundaries(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for i in (1, 2):
                Image.new('RGB', (32, 18), 'navy').save(root / f'{i}.png')
            base = dict(project_id='new', slide_count=2,
                        review_policy='user_authorized_self_review', authorization='user permits continuous work',
                        pages=[dict(slide=i, project_id='new', kind='full_slide_visual', path=f'{i}.png',
                                    status='self_reviewed', review_note='looked at page') for i in (1, 2)])
            def run(d):
                file = root / 'manifest.json'
                file.write_text(json.dumps(d), encoding='utf8')
                return check(file)
            self.assertEqual(run(base), [])
            for field, value in [('kind', 'concept_asset'), ('project_id', 'old'), ('path', 'missing.png'),
                                 ('status', 'pending'), ('review_note', ''), ('path', '1.png')]:
                d = copy.deepcopy(base)
                d['pages'][1][field] = value
                self.assertTrue(run(d), (field, value))
            d = copy.deepcopy(base); d['pages'].pop()
            self.assertTrue(run(d))
            d = copy.deepcopy(base); d['authorization'] = ''
            self.assertTrue(run(d))
            d = copy.deepcopy(base); d['review_policy'] = 'user_approval'
            self.assertTrue(run(d))
            for p in d['pages']:
                p['status'] = 'approved'
            self.assertEqual(run(d), [])
            (root/'2.png').write_text('not an image')
            self.assertTrue(run(base))


if __name__ == '__main__':
    unittest.main()
