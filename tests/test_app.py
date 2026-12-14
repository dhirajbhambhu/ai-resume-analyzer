import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from resume_parser import split_sections
from scoring import ats_score, match_job
from skills import detect_skills

RESUME = """Summary
Java backend developer
Skills: Java, Spring Boot, MySQL
Projects
Built 12 endpoints using Spring Boot and MySQL
Education
B.Tech Computer Science
"""


class AppTests(unittest.TestCase):
    def test_java_script_and_verbs(self):
        found = detect_skills("I excel at JavaScript and render pages")
        self.assertIn("javascript", found)
        self.assertNotIn("java", found)
        self.assertNotIn("excel", found)
        self.assertNotIn("render", found)

    def test_heading_with_colon(self):
        self.assertIn("Skills", split_sections(RESUME))

    def test_job_without_known_skills(self):
        self.assertIsNone(match_job(RESUME, "We need a friendly person")["coverage"])

    def test_missing_skill(self):
        self.assertEqual(match_job(RESUME, "Java and AWS")["missing"], ["aws"])

    def test_score_range(self):
        total, _ = ats_score(RESUME, [], "Java, Spring Boot, AWS")
        self.assertTrue(0 <= total <= 100)
        self.assertEqual(ats_score("", [])[0], 0)


if __name__ == "__main__":
    unittest.main()
