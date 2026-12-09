import platform
import subprocess
import unittest

import github


@unittest.skipUnless(platform.system().lower() == "linux", "Only tests on Linux")
class RequestLib(unittest.TestCase):
    niquests_installed = subprocess.call("pip freeze | grep niquests", shell=True) == 0

    @unittest.skipUnless(niquests_installed, "No niquests package installed")
    def testActiveWithNiquestsInstalled(self):
        self.assertEqual(github.requestlib.active, "niquests")

    @unittest.skipIf(niquests_installed, "The niquests package is installed")
    def testActiveWithoutNiquestsInstalled(self):
        self.assertEqual(github.requestlib.active, "requests")
