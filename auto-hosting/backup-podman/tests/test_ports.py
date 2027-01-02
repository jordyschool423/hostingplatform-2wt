import unittest

from controller.ports import find_available_port

class TestPorts(unittest.TestCase):
    def test_port_8000(self):
        result = find_available_port(set())
        self.assertEqual(result,8000)

    def test_ports8000_8002_in_use(self):
        result = find_available_port({8000,8001,8002})
        self.assertEqual(result , 8003)

    def test_test_port_8002_free_8003_not(self):
        result = find_available_port({8000,8001,8003})
        self.assertEqual(result, 8002)

    def test_no_available_ports(self):
        with self.assertRaises(RuntimeError):
            find_available_port(set(range(8000,9000)))