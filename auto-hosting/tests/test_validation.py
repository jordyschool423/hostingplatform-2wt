import unittest

from controller.validation import validate_identifier

class TestIdentifierValidation(unittest.TestCase):
    def test_valid_student_identifier(self):
        result = validate_identifier("student123")
        self.assertTrue(result)

    def test_valid_project_id(self):
        result = validate_identifier("project456")
        self.assertTrue(result)
    
    def test_identifier_too_short(self):
        result = validate_identifier("ab")
        self.assertFalse(result)

    def test_id_containing_slash(self):
        result = validate_identifier("student/123")
        self.assertFalse(result)
    
    def test_id_start_with_number(self):
        result = validate_identifier("123student")
        self.assertFalse(result)

    def test_id_empty(self):
        result = validate_identifier("")
        self.assertFalse(result)

    def test_id_containing_only_chars(self):
        result = validate_identifier("abc")
        self.assertTrue(result)
    
    def test_id_32_char_long(self):
        result = validate_identifier("a"*32)
        self.assertTrue(result)

    def test_id_too_long(self):
        result = validate_identifier("a"*33)
        self.assertFalse(result)