#!/usr/bin/env python3
"""
AI DevOps Agent — Autonomous code review, testing, and deployment.

Usage:
    python agent.py --mode full        # Run all agents
    python agent.py --mode review      # Code review only
    python agent.py --mode deploy      # Deployment only
    python agent.py --mode monitor     # Monitoring only
"""

import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path

from agents.planner import PlanningAgent
from agents.coder import CodingAgent
from agents.tester import TestingAgent
from agents.deployer import DeploymentAgent
from agents.monitor import MonitoringAgent
from core.memory import SharedMemory
from core.skills import SkillRegistry
from integrations.github import GitHubClient
from integrations.jira import JiraClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("agent.log"),
    ],
)
logger = logging.getLogger("devops-agent")


class DevOpsAgent:
    """Main orchestrator for the AI DevOps pipeline."""

    def __init__(self):
        self.memory = SharedMemory()
        self.skills = SkillRegistry()
        self.github = GitHubClient(token=os.getenv("GITHUB_TOKEN"))
        self.jira = JiraClient(token=os.getenv("JIRA_TOKEN"))

        # Initialize agents
        self.planner = PlanningAgent(self.memory, self.skills)
        self.coder = CodingAgent(self.memory, self.skills)
        self.tester = TestingAgent(self.memory, self.skills)
        self.deployer = DeploymentAgent(self.memory, self.skills)
        self.monitor = MonitoringAgent(self.memory, self.skills)

        logger.info("DevOps Agent initialized")
        logger.info(f"Loaded {len(self.skills)} skills")

    def run_review(self, pr_number: int) -> dict:
        """Review a PR: analyze code, run tests, provide feedback."""
        logger.info(f"Starting review for PR #{pr_number}")

        # Fetch PR details
        pr = self.github.get_pr(pr_number)
        diff = self.github.get_pr_diff(pr_number)

        # Plan review
        plan = self.planner.plan_review(pr, diff)

        # Analyze code
        analysis = self.coder.analyze_diff(diff, plan)

        # Run tests
        test_results = self.tester.run_pr_tests(pr_number)

        # Generate review
        review = self.coder.generate_review(analysis, test_results)

        # Post review
        self.github.post_review(pr_number, review)

        # Store results
        self.memory.store(f"pr_review_{pr_number}", {
            "timestamp": datetime.now().isoformat(),
            "pr": pr_number,
            "score": analysis["quality_score"],
            "issues_found": len(analysis["issues"]),
            "tests_passed": test_results["passed"],
        })

        logger.info(f"PR #{pr_number} reviewed: score {analysis['quality_score']}/10")
        return review

    def run_deploy(self, branch: str = "main") -> dict:
        """Deploy to production: build, test, deploy, verify."""
        logger.info(f"Starting deployment from {branch}")

        # Plan deployment
        plan = self.planner.plan_deployment(branch)

        # Run tests
        test_results = self.tester.run_full_suite()

        if not test_results["all_passed"]:
            logger.warning("Tests failed, aborting deployment")
            return {"status": "aborted", "reason": "test_failure"}

        # Deploy
        deploy_result = self.deployer.deploy(plan)

        # Verify
        health = self.monitor.verify_deployment(deploy_result)

        # Store results
        self.memory.store(f"deploy_{deploy_result['version']}", {
            "timestamp": datetime.now().isoformat(),
            "version": deploy_result["version"],
            "status": deploy_result["status"],
            "health": health["status"],
        })

        logger.info(f"Deployed {deploy_result['version']}: {health['status']}")
        return deploy_result

    def run_monitor(self) -> dict:
        """Check system health and detect anomalies."""
        metrics = self.monitor.collect_metrics()
        anomalies = self.monitor.detect_anomalies(metrics)

        if anomalies:
            logger.warning(f"Detected {len(anomalies)} anomalies")
            for anomaly in anomalies:
                self.monitor.alert(anomaly)

        return {
            "metrics": metrics,
            "anomalies": anomalies,
            "timestamp": datetime.now().isoformat(),
        }

    def run_full(self) -> dict:
        """Run the full pipeline: review pending PRs, deploy if ready, monitor."""
        results = {"reviews": [], "deploys": [], "monitoring": None}

        # Review pending PRs
        pending_prs = self.github.get_pending_prs()
        for pr in pending_prs[:5]:  # Limit to 5 per cycle
            results["reviews"].append(self.run_review(pr["number"]))

        # Check if main is ready for deployment
        if self.planner.should_deploy():
            results["deploys"].append(self.run_deploy())

        # Always monitor
        results["monitoring"] = self.run_monitor()

        return results


def main():
    import argparse

    parser = argparse.ArgumentParser(description="AI DevOps Agent")
    parser.add_argument("--mode", choices=["full", "review", "deploy", "monitor"],
                       default="full", help="Operation mode")
    parser.add_argument("--pr", type=int, help="PR number for review mode")
    args = parser.parse_args()

    agent = DevOpsAgent()

    if args.mode == "review":
        if not args.pr:
            print("Error: --pr required for review mode")
            sys.exit(1)
        result = agent.run_review(args.pr)
    elif args.mode == "deploy":
        result = agent.run_deploy()
    elif args.mode == "monitor":
        result = agent.run_monitor()
    else:
        result = agent.run_full()

    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
