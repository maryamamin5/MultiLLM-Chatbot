import streamlit as st
from router import route_query
import time

st.set_page_config(
    page_title="Multi-LLM Chatbot",
    page_icon="✦",
    layout="centered"
)

st.markdown("""
<style>
.chat-header {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 1rem 0 0.5rem;
    border-bottom: 1px solid #e5e7eb;
    margin-bottom: 1.5rem;
}
.dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.dot-groq   { background: #8B5CF6; }
.dot-openai { background: #10B981; }

.badge {
    display: inline-block;
    font-size: 11px;
    padding: 2px 9px;
    border-radius: 20px;
    font-weight: 500;
    margin-right: 4px;
}
.badge-groq     { background: #EDE9FE; color: #5B21B6; }
.badge-openai   { background: #D1FAE5; color: #065F46; }
.badge-info     { background: #F3F4F6; color: #6B7280; border: 1px solid #E5E7EB; }
.badge-fallback { background: #FEF3C7; color: #92400E; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="chat-header">
    <span class="dot dot-groq"></span>
    <span class="dot dot-openai"></span>
    <span style="font-size:17px; font-weight:600;">Multi-LLM Chatbot</span>
    <span style="margin-left:auto; font-size:12px; color:#9CA3AF;">Routes automatically ✦</span>
</div>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({
        "role": "assistant",
        "content": "Hi! Ask me anything — simple questions go to Groq ⚡, complex ones to OpenAI 🧠",
        "meta": None
    })

# Display messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("meta"):
            m = msg["meta"]
            model        = m["model"]
            model_choice = m["model_choice"]
            reason       = m["reason"]
            badge_class  = "badge-groq" if "Groq" in model else "badge-openai"
            model_icon   = "⚡ Groq" if model_choice == "groq" else "🧠 OpenAI"
            fallback_badge = (
                '<span class="badge badge-fallback">⚠️ Fallback used</span>'
                if m["fallback_used"] else ""
            )
            st.markdown(f"""
            <div style="margin-top:6px;">
                <span class="badge {badge_class}">{model}</span>
                <span class="badge badge-info">⏱ {m['time']}s</span>
                <span class="badge badge-info">🪙 {m['tokens']} tokens</span>
                <span class="badge badge-info">🤖 Routed to {model_icon}</span>
                {fallback_badge}
            </div>
            <div style="font-size:11px; color:gray; margin-top:5px;">💡 {reason}</div>
            """, unsafe_allow_html=True)

# Input
if user_input := st.chat_input("Ask me anything..."):
    st.session_state.messages.append({
        "role": "user", "content": user_input, "meta": None
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            start  = time.time()
            result = route_query(user_input)
            elapsed = round(time.time() - start, 2)

        st.markdown(result["response"])

        model        = result["model"]
        model_choice = result["model_choice"]
        reason       = result["reason"]
        badge_class  = "badge-groq" if "Groq" in model else "badge-openai"
        model_icon   = "⚡ Groq" if model_choice == "groq" else "🧠 OpenAI"
        fallback_badge = (
            '<span class="badge badge-fallback">⚠️ Fallback used</span>'
            if result["fallback_used"] else ""
        )
        st.markdown(f"""
        <div style="margin-top:6px;">
            <span class="badge {badge_class}">{model}</span>
            <span class="badge badge-info">⏱ {elapsed}s</span>
            <span class="badge badge-info">🪙 {result['tokens']} tokens</span>
            <span class="badge badge-info">🤖 Routed to {model_icon}</span>
            {fallback_badge}
        </div>
        <div style="font-size:11px; color:gray; margin-top:5px;">💡 {reason}</div>
        """, unsafe_allow_html=True)

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["response"],
        "meta": {
            "model":        model,
            "time":         elapsed,
            "tokens":       result["tokens"],
            "model_choice": result["model_choice"],
            "reason":       result["reason"],
            "fallback_used": result["fallback_used"]
        }
    })