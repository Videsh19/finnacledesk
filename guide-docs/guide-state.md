# G.U.I.D.E. State - Module 3a

**Current Stage:** Finish  
**Completed Stages:** Start, Requirements, Execution Plan, Code Generation Plan, Code and Test Run

## Overview
Module 3a adds the first tool for private data: `get_my_expense_claims`. This tool returns an employee's own expense claims, with security enforced by reading who is asking from the system context, never from the AI model's arguments.

## Module Complete
All success criteria met:
- pytest tests/test_module3a.py: 7 passed
- tools_check.py --as E017: shows only EXP-0033
- tools_check.py --as E012: shows EXP-0031 and EXP-0027 (newest first)
- check.py: 8/8 checks passed

Ready for commit.
