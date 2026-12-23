from helper import ScriptTestCase


class IshTest(ScriptTestCase):
    def test_requires_the_shim(self):
        output = self.assert_status(0, "bash", "-c", ". bin/i.sh")
        self.assertEqual(output, "Please $(shim) before sourcing i.sh\n")

    def test_loads_the_log_module(self):
        output = self.assert_status(
            0, "bash", "-c", '$(shim) && . bin/i.sh && log:: "my message"'
        )
        self.assertIn("my message", output)
