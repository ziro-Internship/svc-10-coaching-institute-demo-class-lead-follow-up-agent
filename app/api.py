
"""FastAPI backend and Web Chat channel for the coaching agent."""

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from langchain_core.messages import HumanMessage, ToolMessage
from pydantic import BaseModel, Field, field_validator

from app.graph import build_graph

from app.tracing import get_langfuse_handler

import logging

load_dotenv()

app = FastAPI(
    title="Coaching Institute AI Agent",
    description="Web Chat channel for the Coaching Institute Agent",
    version="1.0.0"
)

logger = logging.getLogger(__name__)

graph = build_graph()

langfuse_handler = get_langfuse_handler()


# -----------------------------
# Request models
# -----------------------------

class ChatIn(BaseModel):

    thread_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=4000)

    @field_validator("thread_id", "message")
    @classmethod
    def reject_blank_values(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value


class ApproveIn(BaseModel):

    thread_id: str = Field(min_length=1, max_length=100)
    approve: bool

    @field_validator("thread_id")
    @classmethod
    def reject_blank_thread(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Thread ID cannot be empty.")

        return value


# -----------------------------
# Response helpers
# -----------------------------

def content_to_text(content):

    if isinstance(content, str):
        return content

    if isinstance(content, list):

        parts = []

        for block in content:

            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))

        return "\n".join(parts)

    return str(content)


def format_result(result):

    return {
        "reply": content_to_text(
            result["messages"][-1].content
        ),
        "pending_action": result.get("pending_action"),
        "route_status": result.get("route_status")
    }


# -----------------------------
# Web Chat interface
# -----------------------------

CHAT_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>Coaching Institute AI Assistant</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f3f4f6;
    color: #1f2937;
}

.container {
    max-width: 850px;
    margin: 35px auto;
    padding: 20px;
}

.header {
    background: #4338ca;
    color: white;
    padding: 22px;
    border-radius: 14px 14px 0 0;
}

.header h2 {
    margin: 0 0 8px;
}

.header p {
    margin: 0;
    opacity: 0.9;
}

.chat-box {
    background: white;
    height: 480px;
    overflow-y: auto;
    padding: 20px;
    border: 1px solid #e5e7eb;
}

.message {
    padding: 12px 15px;
    border-radius: 12px;
    margin: 12px 0;
    max-width: 80%;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.user {
    background: #e0e7ff;
    margin-left: auto;
}

.agent {
    background: #f3f4f6;
    margin-right: auto;
}

.approval {
    border: 1px solid #f59e0b;
    background: #fffbeb;
    padding: 16px;
    border-radius: 12px;
    margin: 15px 0;
}

.approval button {
    padding: 10px 18px;
    margin: 10px 8px 0 0;
    border: none;
    border-radius: 7px;
    cursor: pointer;
}

.approve {
    background: #16a34a;
    color: white;
}

.reject {
    background: #dc2626;
    color: white;
}

.input-area {
    display: flex;
    gap: 10px;
    background: white;
    padding: 15px;
    border: 1px solid #e5e7eb;
    border-radius: 0 0 14px 14px;
}

input {
    flex: 1;
    padding: 13px;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    font-size: 15px;
    min-width: 0;
}

#send {
    background: #4338ca;
    color: white;
    border: none;
    padding: 12px 22px;
    border-radius: 8px;
    cursor: pointer;
}

button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

.status {
    color: #6b7280;
    font-size: 13px;
    margin-top: 12px;
}

@media (max-width: 600px) {
    .container {
        margin: 0;
        padding: 8px;
    }

    .chat-box {
        height: 65vh;
    }

    .message {
        max-width: 92%;
    }
}
</style>
</head>

<body>

<div class="container">

    <div class="header">
        <h2>Coaching Institute AI Assistant</h2>
        <p>Ask about courses, fees and demo classes.</p>
    </div>

    <div id="chat" class="chat-box">
        <div class="message agent">
            Hello! Welcome to our coaching institute.
            How can I help you today?
        </div>
    </div>

    <div class="input-area">
        <input
            id="message"
            type="text"
            placeholder="Type your message..."
            maxlength="4000"
        >

        <button id="send" onclick="sendMessage()">
            Send
        </button>
    </div>

    <div id="status" class="status">
        Connected to the coaching agent.
    </div>

</div>

<script>

const threadId =
    "web-" +
    (window.crypto && crypto.randomUUID
        ? crypto.randomUUID()
        : Date.now().toString());

const chat = document.getElementById("chat");
const input = document.getElementById("message");
const sendButton = document.getElementById("send");
const statusText = document.getElementById("status");

let waitingForApproval = false;


function addMessage(text, type) {

    const div = document.createElement("div");

    div.className = "message " + type;

    // Use textContent to prevent HTML/script injection.
    div.textContent = text;

    chat.appendChild(div);

    chat.scrollTop = chat.scrollHeight;
}


function setBusy(busy) {

    sendButton.disabled = busy;
    input.disabled = busy;
}


function showApproval(action) {

    waitingForApproval = true;
    setBusy(true);

    const card = document.createElement("div");
    card.className = "approval";

    const heading = document.createElement("strong");
    heading.textContent = "Human approval required";

    const details = document.createElement("pre");
    details.style.whiteSpace = "pre-wrap";
    details.textContent = JSON.stringify(action, null, 2);

    const approveButton = document.createElement("button");
    approveButton.className = "approve";
    approveButton.textContent = "Approve";

    const rejectButton = document.createElement("button");
    rejectButton.className = "reject";
    rejectButton.textContent = "Reject";

    approveButton.onclick = () => decideApproval(true, card);
    rejectButton.onclick = () => decideApproval(false, card);

    card.appendChild(heading);
    card.appendChild(details);
    card.appendChild(approveButton);
    card.appendChild(rejectButton);

    chat.appendChild(card);
    chat.scrollTop = chat.scrollHeight;
}


async function decideApproval(approved, card) {

    const buttons = card.querySelectorAll("button");

    buttons.forEach(button => button.disabled = true);

    statusText.textContent = "Processing approval decision...";

    try {

        const response = await fetch("/approve", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                thread_id: threadId,
                approve: approved
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Approval failed.");
        }

        card.remove();

        waitingForApproval = false;
        setBusy(false);

        addMessage(data.reply, "agent");

        statusText.textContent = "Connected to the coaching agent.";

    } catch (error) {

        buttons.forEach(button => button.disabled = false);

        statusText.textContent = error.message;
    }
}


async function sendMessage() {

    const message = input.value.trim();

    if (!message || waitingForApproval) {
        return;
    }

    addMessage(message, "user");

    input.value = "";

    setBusy(true);

    statusText.textContent = "Agent is thinking...";

    try {

        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                thread_id: threadId,
                message: message
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Chat request failed.");
        }

        addMessage(data.reply, "agent");

        if (data.pending_action) {

            showApproval(data.pending_action);

        } else {

            setBusy(false);
        }

        statusText.textContent =
            data.pending_action
                ? "Waiting for human approval."
                : "Connected to the coaching agent.";

    } catch (error) {

        setBusy(false);

        addMessage("Error: " + error.message, "agent");

        statusText.textContent = "Connection error.";
    }
}


input.addEventListener("keydown", event => {

    if (event.key === "Enter") {
        sendMessage();
    }

});

</script>

</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def web_chat():
    """Display the browser-based student chat interface."""
    return HTMLResponse(content=CHAT_PAGE)


# -----------------------------
# Health check
# -----------------------------

@app.get("/health")
def health():
    return {"ok": True}


# -----------------------------
# Chat endpoint
# -----------------------------


@app.post("/chat")
def chat(body: ChatIn):

    config = {
        "configurable": {
            "thread_id": body.thread_id
        }
    }

    if langfuse_handler:
        config["callbacks"] = [langfuse_handler]

    try:
        out = graph.invoke(
            {
                "messages": [
                    HumanMessage(content=body.message)
                ]
            },
            config
        )

        return format_result(out)

    except Exception:
        logger.exception("Chat request failed")

        raise HTTPException(
            status_code=503,
            detail=(
                "The coaching assistant is temporarily unavailable. "
                "Please try again."
            )
        )



# -----------------------------
# Human approval endpoint
# -----------------------------

@app.post("/approve")
def approve(body: ApproveIn):

    config = {
        "configurable": {
            "thread_id": body.thread_id
        }
    }

    if langfuse_handler:
        config["callbacks"] = [langfuse_handler]

    snapshot = graph.get_state(config)

    pending_action = snapshot.values.get("pending_action")

    if not pending_action:
        raise HTTPException(
            status_code=409,
            detail="There is no pending action to approve."
        )

    if not body.approve:

        # Close the pending tool call with a rejection result.
        # This keeps the conversation history valid.
        graph.update_state(
            config,
            {
                "messages": [
                    ToolMessage(
                        content="The human reviewer rejected this action.",
                        tool_call_id=pending_action["id"]
                    )
                ],
                "pending_action": None,
                "approved": False,
                "route_status": "cancelled"
            }
        )

        return {
            "reply": "The action was rejected and cancelled.",
            "pending_action": None,
            "route_status": "cancelled"
        }

    # Approve the exact action currently waiting.
    graph.update_state(
        config,
        {"approved": True},
        as_node="agent"
    )

    out = graph.invoke(None, config)

    return format_result(out)
