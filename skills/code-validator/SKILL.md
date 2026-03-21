# Code Validator Skill

A sub-agent that validates coding requirements by delegating implementation to Claude Code via ACP, then validates the output matches the requirements.

## Purpose

This skill creates a pattern for:
1. Taking a coding requirement
2. Delegating to Claude Code (ACP harness) for implementation
3. Validating the implementation matches the requirements
4. Iterating until requirements are met

## When to Use

Use this skill when:
- You have a coding requirement that needs implementation
- You want to validate the implementation before delivering
- The task involves writing or modifying code

## How It Works

### Step 1: Receive Requirement

When you receive a coding task, first analyze it:
- What is the expected output?
- What are the acceptance criteria?
- What files/modules should be affected?

### Step 2: Spawn Claude Code via ACP

Use `sessions_spawn` with `runtime: "acp"` to delegate to Claude Code:

```javascript
sessions_spawn({
  runtime: "acp",
  agentId: "claude-code", // or appropriate ACP harness ID
  task: `<coding-task>
## Requirement
{clear description of what to implement}

## Acceptance Criteria
- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Criterion 3

## Files to Modify
- file1.py
- file2.py

## Constraints
- Maximum 500 lines of code
- Follow existing code style
- Add tests if applicable
</coding-task>`,
  cwd: "/path/to/repo",
  mode: "run" // one-shot execution
})
```

### Step 3: Validate Implementation

After Claude Code completes, validate:

1. **Check files were modified:**
   ```bash
   git diff --stat
   ```

2. **Run tests:**
   ```bash
   npm test  # or appropriate test command
   ```

3. **Check line count:**
   ```bash
   git diff --shortstat
   ```

4. **Manual review:**
   - Read the changed files
   - Verify logic matches requirements
   - Check for edge cases

### Step 4: Iterate if Needed

If validation fails:
1. Document what's wrong
2. Spawn another ACP session with feedback
3. Repeat until validation passes

### Step 5: Report Results

Report back with:
- What was implemented
- Test results
- PR link (if applicable)
- Any notes or caveats

## Example Usage

```
User: "Add a function to calculate Fibonacci numbers in src/math.py"

Agent reads this skill, then:

1. Analyzes requirement:
   - Add function to src/math.py
   - Function name: fibonacci (implied)
   - Should handle edge cases (n=0, negative, etc.)

2. Spawns Claude Code:
   sessions_spawn({
     runtime: "acp",
     task: "Add fibonacci(n) function to src/math.py. Include docstring, handle edge cases (n<0, n=0, n=1). Add unit tests.",
     cwd: project_path
   })

3. Validates:
   - Checks src/math.py for fibonacci function
   - Runs tests
   - Reviews implementation

4. Reports:
   "Added fibonacci(n) to src/math.py. Tests pass. Ready for review."
```

## Validation Checklist

When validating, check:

- [ ] Files mentioned were actually modified
- [ ] No unintended side effects in other files
- [ ] Tests pass (if tests exist)
- [ ] Code follows project conventions
- [ ] Line count within limits (<500 lines)
- [ ] No hardcoded secrets or sensitive data
- [ ] Edge cases handled
- [ ] Error handling present where needed

## Configuration

Set these in the task context:
- `max_lines`: Maximum lines of code allowed (default: 500)
- `target_lines`: Target lines for clean PRs (default: 100)
- `test_command`: Command to run tests
- `lint_command`: Command to run linter

## Notes

- The validator agent does NOT write code itself
- It only delegates and validates
- If requirements are unclear, ask for clarification before delegating
- Always validate in a clean working directory