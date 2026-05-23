"""Skill registry for reusable workflows."""

class SkillRegistry:
    def __init__(self):
        self._skills = {
            "code_review": {"name": "Code Review", "version": "1.2.0"},
            "auto_deploy": {"name": "Auto Deploy", "version": "1.0.0"},
            "security_scan": {"name": "Security Scan", "version": "1.1.0"},
            "perf_monitor": {"name": "Performance Monitor", "version": "1.0.0"},
        }

    def __len__(self):
        return len(self._skills)
