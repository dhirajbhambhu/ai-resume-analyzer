"""Skill list and keyword detection."""
import re

SKILL_ALIASES = {
    "java": ["java", "core java"],
    "python": ["python"],
    "c++": ["c++"],
    "c": ["c programming", "c language"],
    "javascript": ["javascript", "java script"],
    "typescript": ["typescript"],
    "react": ["react", "react.js", "reactjs"],
    "angular": ["angular"],
    "node.js": ["node.js", "nodejs"],
    "html": ["html", "html5"],
    "css": ["css", "css3"],
    "tailwind css": ["tailwind", "tailwind css"],
    "spring": ["spring framework"],
    "spring boot": ["spring boot", "springboot"],
    "spring mvc": ["spring mvc"],
    "spring security": ["spring security"],
    "spring data jpa": ["spring data jpa", "jpa"],
    "spring ai": ["spring ai"],
    "hibernate": ["hibernate"],
    "jdbc": ["jdbc"],
    "microservices": ["microservices", "microservice"],
    "oop": ["oop", "oops", "object oriented programming", "object-oriented programming"],
    "sql": ["sql", "structured query language"],
    "mysql": ["mysql"],
    "postgresql": ["postgresql", "postgres"],
    "mongodb": ["mongodb", "mongo db"],
    "redis": ["redis"],
    "kafka": ["kafka"],
    "rabbitmq": ["rabbitmq"],
    "rest api": ["rest api", "rest apis", "restful api", "restful apis",
                 "restful services", "restful web services"],
    "jwt": ["jwt", "json web token", "json web tokens"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure"],
    "linux": ["linux"],
    "git": ["git"],
    "github": ["github"],
    "github actions": ["github actions"],
    "jenkins": ["jenkins"],
    "ci/cd": ["ci/cd", "continuous integration", "continuous deployment"],
    "maven": ["maven"],
    "gradle": ["gradle"],
    "junit": ["junit", "junit 5"],
    "mockito": ["mockito"],
    "postman": ["postman"],
    "swagger": ["swagger", "openapi", "open api"],
    "data structures": ["data structures", "data structure", "dsa"],
    "algorithms": ["algorithms", "dsa"],
    "machine learning": ["machine learning"],
    "deep learning": ["deep learning"],
    "artificial intelligence": ["artificial intelligence"],
    "streamlit": ["streamlit"],
    "ollama": ["ollama"],
    "numpy": ["numpy"],
    "pandas": ["pandas"],
    "railway": ["railway"],
    "aiven": ["aiven"],
    "excel": ["ms excel", "microsoft excel", "advanced excel"],
}

# These are also normal English words, so the capital letter must match.
CASE_SENSITIVE = {"render": ["Render"]}


def contains_alias(text, alias, ignore_case=True):
    pattern = re.escape(alias).replace(r"\ ", r"\s+")
    flags = re.I if ignore_case else 0
    return bool(re.search(r"(?<![A-Za-z0-9])" + pattern + r"(?![A-Za-z0-9+#])", text, flags))


def has_skill(text, skill):
    if skill in CASE_SENSITIVE:
        return any(contains_alias(text, a, False) for a in CASE_SENSITIVE[skill])
    return any(contains_alias(text, a) for a in SKILL_ALIASES[skill])


def detect_skills(text):
    names = list(SKILL_ALIASES) + list(CASE_SENSITIVE)
    return [name for name in names if has_skill(text, name)]
