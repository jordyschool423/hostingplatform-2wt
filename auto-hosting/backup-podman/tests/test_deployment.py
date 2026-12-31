import unittest

from controller.deployment import create_deployment_plan

class TestDeploymentPlan(unittest.TestCase):
    def test_data_type_plan_is_dict(self):
        result = create_deployment_plan("abc123","test27")
        typeOfResult = isinstance(result,dict)
        self.assertTrue(typeOfResult)
        self.assertEqual(result["pod_name"], "hosting-abc123-test27")
