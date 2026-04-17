import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from orchestrator import create_agent
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()

app = Flask(__name__)
CORS(app)

api_key = os.getenv("OPENAI_API_KEY", "")
agent_executor = create_agent(api_key) if api_key else None

# In-memory session store (demo only)
sessions: dict[str, list] = {}


@app.route("/")
def index():
    return jsonify({"name": "CXBot API", "status": "running", "endpoints": ["/api/health", "/api/chat"]})


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "agent_ready": agent_executor is not None})


@app.route("/api/chat", methods=["POST"])
def chat():
    if not agent_executor:
        return jsonify({"error": "OPENAI_API_KEY not configured"}), 500

    data = request.get_json()
    message = data.get("message", "").strip()
    session_id = data.get("session_id", "default")

    if not message:
        return jsonify({"error": "message is required"}), 400

    chat_history = sessions.get(session_id, [])

    try:
        result = agent_executor.invoke({
            "input": message,
            "chat_history": chat_history,
        })
        reply = result["output"]
        chat_history.append(HumanMessage(content=message))
        chat_history.append(AIMessage(content=reply))
        sessions[session_id] = chat_history

        return jsonify({"reply": reply, "session_id": session_id})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/sessions/<session_id>", methods=["DELETE"])
def clear_session(session_id):
    sessions.pop(session_id, None)
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
