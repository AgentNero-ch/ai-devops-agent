"""Planning Agent — analyzes tasks and creates execution plans."""

class PlanningAgent:
    def __init__(self, memory, skills):
        self.memory = memory
        self.skills = skills

    def plan_review(self, pr, diff):
        return {
            "type": "review",
            "pr": pr["number"],
            "files_changed": len(diff.split("---")),
            "priority": "high" if pr["labels"] else "normal",
        }

    def plan_deployment(self, branch):
        return {
            "type": "deploy",
            "branch": branch,
            "environment": "production",
        }

    def should_deploy(self):
        return True
