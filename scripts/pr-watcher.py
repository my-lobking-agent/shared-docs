#!/usr/bin/env python3
"""
PR Comment Watcher - Polls for new PR comments and notifies when there are changes.

Usage:
    python3 pr-watcher.py init          # Initialize state for all open PRs (optional)
    python3 pr-watcher.py check         # Check for new comments (auto-discovers new PRs, cleans closed)
    python3 pr-watcher.py status        # Show current PR state
    python3 pr-watcher.py comments N    # Show comments for PR #N

Note: `check` automatically discovers new open PRs and removes closed ones from tracking.
      You only need to run `init` once to establish a baseline; subsequent `check` calls
      maintain the state automatically.
"""

import json
import subprocess
import sys
import os
from datetime import datetime
from pathlib import Path

STATE_FILE = Path.home() / ".openclaw" / "workspace" / "pr-watcher-state.json"

def run_gh(args):
    """Run a gh command and return JSON output."""
    result = subprocess.run(
        ["gh"] + args + ["--json", "number,title,state,url,comments,reviewDecision,author"],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        print(f"Error: {result.stderr}", file=sys.stderr)
        return None
    return json.loads(result.stdout)

def get_pr_comments(pr_number):
    """Get all comments for a specific PR."""
    result = subprocess.run(
        ["gh", "api", f"repos/:owner/:repo/pulls/{pr_number}/comments"],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        return []
    return json.loads(result.stdout)

def get_issue_comments(pr_number):
    """Get issue-style comments for a PR."""
    result = subprocess.run(
        ["gh", "api", f"repos/:owner/:repo/issues/{pr_number}/comments"],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        return []
    return json.loads(result.stdout)

def load_state():
    """Load the previous state."""
    if STATE_FILE.exists():
        with open(STATE_FILE) as f:
            return json.load(f)
    return {"prs": {}, "last_check": None}

def save_state(state):
    """Save the current state."""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    state["last_check"] = datetime.now().isoformat()
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

def init_state():
    """Initialize state for all open PRs."""
    print("Initializing PR watcher state...")
    
    # Get all open PRs
    result = subprocess.run(
        ["gh", "pr", "list", "--state", "open", "--json", "number,title,url,author"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"Error listing PRs: {result.stderr}")
        return
    
    prs = json.loads(result.stdout)
    state = {"prs": {}}
    
    for pr in prs:
        pr_num = pr["number"]
        print(f"  PR #{pr_num}: {pr['title']}")
        
        # Get comment counts
        review_comments = get_pr_comments(pr_num)
        issue_comments = get_issue_comments(pr_num)
        
        state["prs"][str(pr_num)] = {
            "title": pr["title"],
            "url": pr["url"],
            "author": pr.get("author", {}).get("login", "unknown"),
            "last_review_comment_id": max([c["id"] for c in review_comments]) if review_comments else 0,
            "last_issue_comment_id": max([c["id"] for c in issue_comments]) if issue_comments else 0,
            "review_comment_count": len(review_comments),
            "issue_comment_count": len(issue_comments),
        }
    
    save_state(state)
    print(f"\nTracking {len(prs)} open PRs.")
    print(f"State saved to: {STATE_FILE}")

def check_for_new_comments():
    """Check for new comments on tracked PRs. Auto-discovers new PRs and cleans up closed ones."""
    state = load_state()
    
    # Get current open PRs
    result = subprocess.run(
        ["gh", "pr", "list", "--state", "open", "--json", "number,title,url,author"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"Error listing PRs: {result.stderr}")
        return
    
    open_prs = json.loads(result.stdout)
    open_pr_numbers = {str(pr["number"]) for pr in open_prs}
    
    # Clean up closed PRs from state
    tracked_prs = set(state.get("prs", {}).keys())
    closed_prs = tracked_prs - open_pr_numbers
    for closed_pr in closed_prs:
        del state["prs"][closed_pr]
        print(f"Removed closed PR #{closed_pr} from tracking")
    
    # Add new PRs that aren't being tracked
    new_prs_added = []
    for pr in open_prs:
        pr_num = str(pr["number"])
        if pr_num not in state["prs"]:
            print(f"Tracking new PR #{pr_num}: {pr['title']}")
            review_comments = get_pr_comments(pr_num)
            issue_comments = get_issue_comments(pr_num)
            state["prs"][pr_num] = {
                "title": pr["title"],
                "url": pr["url"],
                "author": pr.get("author", {}).get("login", "unknown"),
                "last_review_comment_id": max([c["id"] for c in review_comments]) if review_comments else 0,
                "last_issue_comment_id": max([c["id"] for c in issue_comments]) if issue_comments else 0,
                "review_comment_count": len(review_comments),
                "issue_comment_count": len(issue_comments),
            }
            new_prs_added.append(pr_num)
    
    print(f"Checking for new comments (last check: {state.get('last_check', 'never')})...\n")
    
    new_comments_found = []
    
    for pr_num, pr_data in state["prs"].items():
        # Get current comments
        review_comments = get_pr_comments(pr_num)
        issue_comments = get_issue_comments(pr_num)
        
        last_review_id = pr_data.get("last_review_comment_id", 0)
        last_issue_id = pr_data.get("last_issue_comment_id", 0)
        
        # Check for new review comments
        new_review = [c for c in review_comments if c["id"] > last_review_id]
        new_issue = [c for c in issue_comments if c["id"] > last_issue_id]
        
        if new_review or new_issue:
            new_comments_found.append({
                "pr": pr_num,
                "title": pr_data["title"],
                "url": pr_data["url"],
                "new_review_comments": len(new_review),
                "new_issue_comments": len(new_issue),
                "details": {
                    "review": new_review,
                    "issue": new_issue
                }
            })
        
        # Update state
        pr_data["last_review_comment_id"] = max([c["id"] for c in review_comments]) if review_comments else last_review_id
        pr_data["last_issue_comment_id"] = max([c["id"] for c in issue_comments]) if issue_comments else last_issue_id
        pr_data["review_comment_count"] = len(review_comments)
        pr_data["issue_comment_count"] = len(issue_comments)
    
    save_state(state)
    
    if new_comments_found:
        print("=" * 60)
        print("NEW COMMENTS FOUND!")
        print("=" * 60)
        
        for item in new_comments_found:
            print(f"\n📌 PR #{item['pr']}: {item['title']}")
            print(f"   URL: {item['url']}")
            if item['new_review_comments']:
                print(f"   🔍 {item['new_review_comments']} new review comment(s)")
            if item['new_issue_comments']:
                print(f"   💬 {item['new_issue_comments']} new issue comment(s)")
            
            # Print comment details
            for comment in item['details'].get('review', []):
                author = comment.get('user', {}).get('login', 'unknown')
                body = comment.get('body', '')[:100]
                print(f"      - @{author}: {body}...")
            
            for comment in item['details'].get('issue', []):
                author = comment.get('user', {}).get('login', 'unknown')
                body = comment.get('body', '')[:100]
                print(f"      - @{author}: {body}...")
        
        print("\n" + "=" * 60)
        return new_comments_found
    else:
        print("No new comments found.")
        return []

def show_status():
    """Show current state of tracked PRs."""
    state = load_state()
    
    if not state["prs"]:
        print("No PRs being tracked. Run 'init' first.")
        return
    
    print(f"PR Watcher Status (last check: {state.get('last_check', 'never')})")
    print("=" * 60)
    
    for pr_num, pr_data in state["prs"].items():
        print(f"\nPR #{pr_num}: {pr_data['title']}")
        print(f"  Author: {pr_data['author']}")
        print(f"  URL: {pr_data['url']}")
        print(f"  Review comments: {pr_data.get('review_comment_count', 0)}")
        print(f"  Issue comments: {pr_data.get('issue_comment_count', 0)}")

def show_comments(pr_num):
    """Show all comments for a specific PR."""
    print(f"Comments for PR #{pr_num}:")
    print("=" * 60)
    
    # Review comments
    review_comments = get_pr_comments(pr_num)
    if review_comments:
        print("\n🔍 Review Comments:")
        for c in review_comments:
            author = c.get('user', {}).get('login', 'unknown')
            path = c.get('path', 'unknown')
            line = c.get('line', 'unknown')
            body = c.get('body', '')
            print(f"\n  @{author} on {path}:{line}")
            print(f"  {body[:200]}{'...' if len(body) > 200 else ''}")
    
    # Issue comments
    issue_comments = get_issue_comments(pr_num)
    if issue_comments:
        print("\n💬 General Comments:")
        for c in issue_comments:
            author = c.get('user', {}).get('login', 'unknown')
            body = c.get('body', '')
            created = c.get('created_at', 'unknown')
            print(f"\n  @{author} at {created}")
            print(f"  {body[:200]}{'...' if len(body) > 200 else ''}")
    
    if not review_comments and not issue_comments:
        print("No comments found.")

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "init":
        init_state()
    elif command == "check":
        check_for_new_comments()
    elif command == "status":
        show_status()
    elif command == "comments":
        if len(sys.argv) < 3:
            print("Usage: pr-watcher.py comments <pr_number>")
            sys.exit(1)
        show_comments(sys.argv[2])
    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)

if __name__ == "__main__":
    main()