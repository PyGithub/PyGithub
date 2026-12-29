import unittest
from unittest import mock

import github


class FileTest(unittest.TestCase):
    def testPatchIsNoneWhenAbsent(self):
        # A diff entry without a patch (e.g. a binary file) has patch None
        requester = mock.Mock()
        file = github.File.File(requester, {}, {"filename": "image.png", "status": "added"})
        self.assertIsNone(file.patch)

    def testPatchIsStringWhenPresent(self):
        requester = mock.Mock()
        file = github.File.File(
            requester,
            {},
            {"filename": "index.py", "status": "modified", "patch": "@@ -1 +1 @@"},
        )
        self.assertEqual(file.patch, "@@ -1 +1 @@")
