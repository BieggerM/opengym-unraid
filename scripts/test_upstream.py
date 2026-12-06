import unittest
from upstream import amd64_digest, needs_rebuild, release_version


class UpdateDetection(unittest.TestCase):
    def setUp(self):
        self.labels = {"io.opengym.upstream.api": "api@old", "io.opengym.upstream.web": "web@old",
                       "io.opengym.upstream.mcp": "mcp@old",
                       "org.opencontainers.image.revision": "commit-a"}

    def test_unchanged_images_and_packaging_skip_rebuild(self):
        self.assertFalse(needs_rebuild(self.labels, "api@old", "web@old", "mcp@old", "commit-a"))

    def test_each_input_change_triggers_rebuild(self):
        for inputs in [("api@new", "web@old", "mcp@old", "commit-a"),
                       ("api@old", "web@new", "mcp@old", "commit-a"),
                       ("api@old", "web@old", "mcp@new", "commit-a"),
                       ("api@old", "web@old", "mcp@old", "commit-b")]:
            with self.subTest(inputs=inputs):
                self.assertTrue(needs_rebuild(self.labels, *inputs))

    def test_first_publication_builds(self):
        self.assertTrue(needs_rebuild({}, "api@old", "web@old", "mcp@old", "commit-a"))

    def test_release_tag_requires_matching_stable_labels(self):
        self.assertEqual(release_version("1.4.6", "1.4.6", "1.4.6"), "1.4.6")
        self.assertEqual(release_version("1.4.6", None, "1.4.6"), "")
        self.assertEqual(release_version("1.4.6-rc.1", "1.4.6-rc.1", "1.4.6-rc.1"), "")
        self.assertEqual(release_version("latest", "latest", "latest"), "")
        with self.assertRaises(RuntimeError):
            release_version("1.4.6", "1.4.5", "1.4.6")
        with self.assertRaises(RuntimeError):
            release_version("1.4.6", "1.4.6", "1.4.5")

    def test_selects_amd64_and_ignores_attestations(self):
        digest = "sha256:" + "a" * 64
        manifest = {"manifests": [
            {"digest": "sha256:" + "b" * 64, "platform": {"os": "linux", "architecture": "arm64"}},
            {"digest": digest, "platform": {"os": "linux", "architecture": "amd64"}},
            {"digest": "sha256:" + "c" * 64, "platform": {"os": "unknown", "architecture": "unknown"}},
        ]}
        self.assertEqual(amd64_digest(manifest), digest)

    def test_missing_amd64_and_invalid_digest_fail(self):
        with self.assertRaises(ValueError):
            amd64_digest({"manifests": []})
        with self.assertRaises(ValueError):
            amd64_digest({"digest": "not-a-digest"})


if __name__ == "__main__":
    unittest.main()
