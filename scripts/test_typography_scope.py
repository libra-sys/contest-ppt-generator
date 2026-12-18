import unittest
from copy import deepcopy
from lxml import etree as E
from typography import A, validate_shape


def shape():
    return E.fromstring('''<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
      xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
      <p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="100" cy="100"/></a:xfrm></p:spPr>
      <p:txBody><a:bodyPr/><a:p><a:r><a:rPr sz="2000"/><a:t>普通文字</a:t></a:r></a:p></p:txBody>
    </p:sp>''')


class TypographyScope(unittest.TestCase):
    def test_flat_text_allowed(self):
        validate_shape(shape())

    def test_mixed_run_rejected(self):
        h=shape(); run=deepcopy(h.find('.//'+A+'r'))
        run.find(A+'rPr').set('b','1');h.find('.//'+A+'p').append(run)
        with self.assertRaisesRegex(ValueError,'Mixed'):validate_shape(h)

    def test_rotated_and_inherited_rejected(self):
        h=shape();h.find('.//'+A+'xfrm').set('rot','60000')
        with self.assertRaises(ValueError):validate_shape(h)
        h=shape();r=h.find('.//'+A+'r');r.remove(r.find(A+'rPr'))
        with self.assertRaises(ValueError):validate_shape(h)

    def test_group_rejected(self):
        h=shape();h.tag=h.tag.replace('}sp','}grpSp')
        with self.assertRaises(ValueError):validate_shape(h)


if __name__=='__main__':unittest.main()
