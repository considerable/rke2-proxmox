import datetime as dt
import unittest
from unittest.mock import patch
import ghcr_cleaner as cleaner


class RetentionTests(unittest.TestCase):
    def setUp(self):
        self.image = 'ghcr.io/considerable/test'
        self.digest = 'sha256:' + 'a' * 64
        self.version = {'name': self.digest, 'created_at': '2020-01-01T00:00:00Z',
                        'metadata': {'container': {'tags': ['sha-' + 'b' * 40]}}}
        self.cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=30)

    def test_live_digest_and_tag_survive(self):
        self.assertTrue(cleaner.eligible(self.version, self.image, set(), self.cutoff))
        for ref in (self.image + '@' + self.digest, self.image + ':sha-' + 'b' * 40):
            self.assertFalse(cleaner.eligible(self.version, self.image, {ref}, self.cutoff))

    def test_untagged_and_release_tags_survive(self):
        for tags in ([], ['latest'], ['sha-' + 'b' * 40, 'stable']):
            self.version['metadata']['container']['tags'] = tags
            self.assertFalse(cleaner.eligible(self.version, self.image, set(), self.cutoff))

    def test_nested_tagged_child_survives(self):
        child = 'sha256:' + 'c' * 64
        leaf = 'sha256:' + 'd' * 64
        index = lambda digest: '{"mediaType":"application/vnd.oci.image.index.v1+json","manifests":[{"digest":"' + digest + '"}]}'
        with patch.object(cleaner, 'command', side_effect=[index(child), index(leaf),
                  '{"mediaType":"application/vnd.oci.image.manifest.v1+json"}']):
            protected = cleaner.manifest_dependencies(self.image, [self.version])
        self.assertEqual(protected, {self.image + '@' + child, self.image + '@' + leaf})
        self.version['name'] = child
        self.assertFalse(cleaner.eligible(self.version, self.image, protected, self.cutoff))

    def test_unknown_manifest_fails_closed(self):
        with patch.object(cleaner, 'command', return_value='{}'):
            with self.assertRaises(ValueError):
                cleaner.manifest_dependencies(self.image, [self.version])


if __name__ == '__main__':
    unittest.main()
