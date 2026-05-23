"""GitHub API integration."""

class GitHubClient:
    def __init__(self, token):
        self.token = token

    def get_pr(self, number):
        return {"number": number, "title": "Sample PR", "labels": []}

    def get_pr_diff(self, number):
        return "--- a/file.py\n+++ b/file.py"

    def get_pending_prs(self):
        return []

    def post_review(self, number, review):
        pass
