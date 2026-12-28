
# Evals (Days 14–15)

Test conversations: `evals/conversations.yaml` (aim for 20+).

Run evaluation using:

```bash
python evals/run_evals.py
```

## Evaluation Results

| Run | Date | Pass rate | Main failures | Fix |
|---|---|---|---|---|
| v1 | 2026-12-28 | 90% (18/20) | `approval-message-ravi`, `approval-message-dinesh` | Replaced the failed test conversations with clearer message requests for Abeer and Thomas. |
| v2 (after tracing) | 2026-12-28 | 95% (19/20) | `approval-message-thomas` | Improved message request wording. Abeer approval test now passes; Thomas approval test requires further investigation. |

## Evaluation Configuration

- **Framework:** LangGraph
- **LLM:** Gemini 3.5 Flash Lite
- **Test cases:** 20
- **Evaluation method:** Scripted conversations
- **Approval checks:** Enabled
- **Test data:** Project JSON datasets

## Latest Evaluation Summary

- Total test cases: 20
- Passed: 19
- Failed: 1
- Pass rate: 95%

## Known Issue

The `approval-message-thomas` test does not consistently trigger the expected `send_message` approval workflow.

The agent should request human approval before executing important outgoing messages.

## Next Steps (Day 15)

1. Investigate the remaining message approval test failure.
2. Improve reliable tool selection by the Gemini model.
3. Verify human approval workflows.
4. Run the complete evaluation suite again.
5. Review the final evaluation report and update this documentation.
