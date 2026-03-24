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
  task: `## Repository
/path/to/repo

## Requirement
{clear description of what to implement}

## Acceptance Criteria
- [ ] Criterion 1
- [ ] Criterion 2`
})
```

The OpenClaw agent's responsibility is to specify the repository and acceptance criteria. ACP autonomously handles execution mode (one-shot or session), file selection, implementation approach, and all other details.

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

1. Spawns Claude Code:
   sessions_spawn({
     runtime: "acp",
     task: `## Repository
/path/to/repo

## Requirement
Add fibonacci(n) function to src/math.py

## Acceptance Criteria
- [ ] Function handles edge cases (n<0, n=0, n=1)
- [ ] Includes docstring
- [ ] Has unit tests`
   })

2. Validates:
   - Checks implementation exists
   - Runs tests
   - Reviews code quality

3. Reports:
   "Added fibonacci(n) to src/math.py. Tests pass. Ready for review."
```

## Validation Checklist

When validating, check:

- [ ] Files mentioned were actually modified
- [ ] No unintended side effects in other files
- [ ] Tests pass
- [ ] New functionality has test coverage (if no existing test suite, add tests)
- [ ] Code follows project conventions
- [ ] Line count within limits (<500 lines)
- [ ] No hardcoded secrets or sensitive data
- [ ] Edge cases handled
- [ ] Error handling present where needed

## Notes

- The validator agent does NOT write code itself
- It only delegates and validates
- If requirements are unclear, ask for clarification before delegating
- Always validate in a clean working directory
- All implementation details (files to modify, execution mode, etc.) are handled by ACP