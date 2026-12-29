
"""Day 14-15: Run scripted conversations using the configured LLM.

Run:
    python evals/run_evals.py
"""

import sys
from pathlib import Path

import yaml
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.graph import build_graph  # noqa: E402
from app.tracing import (  # noqa: E402
    get_langfuse_handler,
    flush_langfuse,
)


def check(case: dict, out: dict) -> list[str]:
    """Check whether an evaluation conversation meets expectations."""

    problems = []
    messages = out.get("messages", [])

    if not messages:
        return ["No messages returned by the agent"]

    # Get the final assistant response without pending tool calls.
    assistant_messages = [
        message
        for message in messages
        if isinstance(message, AIMessage)
        and not message.tool_calls
    ]

    reply = (
        str(assistant_messages[-1].content).lower()
        if assistant_messages
        else ""
    )

    # Check expected response text.
    for word in case.get("expect_text", []):
        if word.lower() not in reply:
            problems.append(f"Reply is missing '{word}'")

    # Collect tool calls made during the conversation.
    tools = [
        call["name"]
        for message in messages
        if isinstance(message, AIMessage)
        for call in message.tool_calls
    ]

    # Check expected tool invocation.
    expected_tool = case.get("expect_tool")

    if expected_tool and expected_tool not in tools:
        problems.append(
            f"Expected tool '{expected_tool}' was not called"
        )

    # Check human approval.
    expected_pending = case.get("expect_pending")

    if expected_pending:
        pending = out.get("pending_action") or {}

        if pending.get("name") != expected_pending:
            problems.append(
                f"Expected approval for '{expected_pending}'"
            )

    return problems


def main() -> int:
    """Run all evaluation cases and generate the report."""

    # Load environment variables before initializing the LLM.
    load_dotenv(ROOT / ".env")

    print("\nStarting agent evaluation...")
    print("Configuration: Environment-based LLM selection")

    # Load evaluation conversations.
    eval_file = ROOT / "evals" / "conversations.yaml"

    if not eval_file.exists():
        print("ERROR: evals/conversations.yaml was not found.")
        return 1

    cases = yaml.safe_load(
        eval_file.read_text(encoding="utf-8")
    )

    if not isinstance(cases, list) or not cases:
        print("ERROR: No valid evaluation cases found.")
        return 1

    # Initialize the agent after loading .env.
    graph = build_graph()

    # Initialize optional Langfuse tracing.
    langfuse_handler = get_langfuse_handler()

    if langfuse_handler:
        print("Langfuse tracing: Enabled")
    else:
        print("Langfuse tracing: Disabled")

    rows = []
    passed = 0
    failed = 0

    print(f"\nTotal evaluation cases: {len(cases)}\n")

    for index, case in enumerate(cases, start=1):
        case_id = case.get("id", f"case-{index}")

        try:
            if (
                not isinstance(case.get("say"), str)
                or not case["say"].strip()
            ):
                raise ValueError(
                    "Test conversation is empty or invalid"
                )

            config = {
                "configurable": {
                    "thread_id": f"eval-{case_id}"
                }
            }

            # Attach Langfuse callback when configured.
            if langfuse_handler:
                config["callbacks"] = [langfuse_handler]

            # Run the conversation through the agent.
            out = graph.invoke(
                {
                    "messages": [
                        HumanMessage(content=case["say"])
                    ]
                },
                config,
            )

            problems = check(case, out)

        except Exception as error:
            problems = [
                f"Execution error: {type(error).__name__}: {error}"
            ]

        if problems:
            failed += 1
            status = "FAIL"
            notes = "; ".join(problems)
        else:
            passed += 1
            status = "PASS"
            notes = "All expectations met"

        print(f"[{index}/{len(cases)}] {case_id}: {status}")

        rows.append(
            f"| {case_id} | {status} | {notes} |"
        )

    # Flush pending Langfuse traces.
    if langfuse_handler:
        try:
            flush_langfuse()
            print("\nLangfuse traces flushed successfully.")
        except Exception as error:
            print(f"\nWarning: Could not flush Langfuse: {error}")

    total = len(cases)
    rate = round((passed / total) * 100, 2)

    # Generate evaluation report.
    report = "\n".join([
        "# Agent Evaluation Report",
        "",
        "## Summary",
        "",
        f"- Total test cases: {total}",
        f"- Passed: {passed}",
        f"- Failed: {failed}",
        f"- Pass rate: **{rate}%**",
        "",
        "## Individual Test Results",
        "",
        "| Case | Result | Notes |",
        "|---|---|---|",
        *rows,
        "",
        "## Evaluation Configuration",
        "",
        "- LLM: Selected through LLM_MODEL environment variable",
        "- Framework: LangGraph",
        "- Tracing: Langfuse (optional)",
        "- Evaluation method: Scripted conversations",
        "- Approval checks: Enabled where specified",
        "",
        "## Conclusion",
        "",
        f"The agent passed {passed} out of {total} evaluation cases.",
        "",
    ])

    report_file = ROOT / "evals" / "report.md"
    report_file.parent.mkdir(parents=True, exist_ok=True)
    report_file.write_text(report, encoding="utf-8")

    print("\n" + "=" * 45)
    print("EVALUATION COMPLETED")
    print("=" * 45)
    print(f"Total:     {total}")
    print(f"Passed:    {passed}")
    print(f"Failed:    {failed}")
    print(f"Pass rate: {rate}%")
    print(f"\nReport saved to: {report_file}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
