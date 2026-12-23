import unittest

import numpy as np

from src.reponse_lignees import demo, evaluate, predict


class ResponseTests(unittest.TestCase):
    def setUp(self):
        self.x = {"A": [1, 2], "B": [2, 1], "C": [2, 4]}
        self.y = {"A": [2, 3], "B": [4, 1], "C": [1, 2]}
        self.z = {"D": [3, 5]}

    def test_dual_agrees_with_direct_ridge(self):
        x = np.array(list(self.x.values()))
        y = np.array(list(self.y.values()))
        z = np.array(self.z["D"])
        x, z = (x - x.mean(0)) / x.std(0), (z - x.mean(0)) / x.std(0)
        coefficients = np.linalg.solve(x.T @ x + np.eye(2), x.T @ (y - y.mean(0)))
        actual = predict(self.x, self.y, self.z)
        np.testing.assert_allclose(actual["bras"]["regression"][0], y.mean(0) + z @ coefficients)

    def test_no_shared_origin_or_hidden_response_in_training(self):
        for key in ["A", "a", " A", ""]:
            self.assertEqual(predict(self.x, self.y, {key: [2, 1]})["statut"],
                             "données insuffisantes")
        self.assertEqual(predict(self.x, dict(self.y, D=[1, 2]), self.z)["statut"],
                         "données insuffisantes")

    def test_second_new_line_cannot_change_first_prediction(self):
        one = predict(self.x, self.y, self.z)
        two = predict(self.x, self.y, dict(self.z, E=[1e6, -1e6]))
        for arm in one["bras"]:
            np.testing.assert_allclose(one["bras"][arm][0], two["bras"][arm][0])

    def test_constant_columns_and_tied_neighbors(self):
        result = predict({"A": [0, 3], "B": [2, 3]}, {"A": [2], "B": [6]}, {"C": [1, 9]})
        self.assertEqual(result["bras"]["voisin"], [[4]])
        self.assertEqual(result["bras"]["regression"], [[4]])

    def test_incomplete_or_invalid_inputs(self):
        for values in ([3], [3, None], [True, 1], [float("nan"), 1], [3, 4, 5]):
            self.assertEqual(predict(self.x, self.y, {"D": values})["statut"],
                             "données insuffisantes")

    def test_missing_answer_or_arm_prevents_partial_claim(self):
        result = predict(self.x, self.y, dict(self.z, E=[2, 1]))
        self.assertEqual(evaluate(result, {"D": [2, 1]})["statut"], "données insuffisantes")
        del result["bras"]["voisin"]
        self.assertEqual(evaluate(result, {"E": [1, 2], "D": [2, 1]})["statut"],
                         "données insuffisantes")

    def test_negative_control_is_worse_than_mean(self):
        result = demo()
        self.assertAlmostEqual(result["relation_stable"]["ecarts_apparies"]["moyenne"], -0.4)
        self.assertAlmostEqual(result["relation_inversee"]["ecarts_apparies"]["moyenne"], 0.4)
