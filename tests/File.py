import sys
import unittest
from unittest import mock

import github

if sys.version_info >= (3, 11):
    from typing import assert_type
else:
    from typing_extensions import assert_type


class FileTest(unittest.TestCase):
    def testPatchIsNoneWhenAbsent(self) -> None:
        # A diff entry without a patch (e.g. a binary file) has patch None
        requester = mock.Mock()
        file = github.File.File(requester, {}, {"filename": "image.png", "status": "added"})
        assert_type(file.patch, str | None)
        self.assertIsNone(file.patch)

    def testPatchIsStringWhenPresent(self):
        requester = mock.Mock()
        file = github.File.File(
            requester,
            {},
            {"filename": "index.py", "status": "modified", "patch": "@@ -1 +1 @@"},
        )
        self.assertEqual(file.patch, "@@ -1 +1 @@")
