"""KnowledgeHub preliminary motor claims workbench."""
import uuid
import pandas as pd
import streamlit as st
from src.rag.chain import ask_question
from src.retrieval.retriever import retrieve
from src.tools.claims import get_claim_details
from src.tools.policy import lookup_policy_coverage
from src.tools.estimates import calculate_repair_estimate

st.set_page_config(page_title="KnowledgeHub | Northstar Assurance", layout="wide")
st.title("KnowledgeHub | Northstar Assurance")
st.caption("Motor Claims Resolution Assistant | Policy-grounded answers and preliminary claim review")

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []


def show_table(data, title):
    st.markdown(f"#### {title}")
    if isinstance(data, dict):
        data = [{"Field": k.replace("_", " ").title(), "Value": str(v)} for k, v in data.items()]
    elif isinstance(data, list):
        data = data if all(isinstance(x, dict) for x in data) else [{"Detail": str(x)} for x in data]
    if data:
        st.dataframe(pd.DataFrame(data).astype(str), hide_index=True, use_container_width=True)
    else:
        st.info("No details available.")


with st.sidebar:
    st.subheader("Workspace")
    st.write("Role: **claims_officer**")
    st.info("Preliminary assessments only. No final coverage or payout decisions.")
    if st.button("New conversation", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

knowledge_tab, claims_tab, agents_tab = st.tabs([
    "Knowledge Assistant", "Claims Workspace", "Multi-Agent Workflow"
])

with knowledge_tab:
    st.subheader("Knowledge Assistant")
    mode = st.radio("Mode", ["Ask Gemini", "Search documents"], horizontal=True)
    method = 'hybrid'
    if mode == "Ask Gemini":
        for entry in st.session_state.messages:
            with st.chat_message(entry["role"]):
                st.markdown(entry["content"])
                if entry.get("citations"):
                    show_table(entry["citations"], "Sources")
        question = st.chat_input("Ask about insurance policies and procedures")
        if question and question.strip():
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                try:
                    with st.spinner("Preparing policy-grounded answer..."):
                        result = ask_question(question, method=method, role="claims_officer",
                                              session_id=st.session_state.session_id)
                    answer = result.get("answer", "No answer returned.")
                    citations = result.get("citations", [])
                    st.markdown(answer)
                    if citations:
                        show_table(citations, "Sources")
                    st.session_state.messages.append({"role": "assistant", "content": answer,
                                                      "citations": citations})
                except Exception as exc:
                    st.error(f"Knowledge request failed: {exc}")
    else:
        question = st.text_input("Search policy documents")
        if st.button("Search documents"):
            if not question.strip():
                st.warning("Enter a search query.")
            else:
                try:
                    results = retrieve(question, method=method, role="claims_officer")
                    if not results:
                        st.info("No accessible documents found.")
                    for i, doc in enumerate(results, 1):
                        metadata = doc.get("metadata", {})
                        with st.expander(f"Result {i}: {metadata.get('document_id', 'Document')} | Page {metadata.get('page', 'n/a')}", expanded=i == 1):
                            st.write(doc.get("text", ""))
                            show_table(metadata, "Metadata")
                except Exception as exc:
                    st.error(f"Search failed: {exc}")

with claims_tab:
    st.subheader("Claim Assessment Workspace")
    claim_id = st.text_input("Claim ID", "CLM-1004")
    use_gemini = st.checkbox("Generate Gemini explanation (uses API)", value=False)
    if st.button("Review claim", type="primary"):
        try:
            claim = get_claim_details(claim_id.strip())
            if not claim.get("ok"):
                st.error(claim.get("error_code", "Claim lookup failed"))
            else:
                show_table(claim, "Claim information")
                coverage = lookup_policy_coverage(claim["policy_number"], claim["incident_date"], claim["damage_type"])
                show_table(coverage, "Preliminary policy coverage")
                estimate = calculate_repair_estimate(claim["damage_type"], claim["vehicle_type"], claim["severity"])
                show_table(estimate, "Indicative repair estimate")
                st.caption("Indicative only; policy deductibles and depreciation may apply.")
                if use_gemini:
                    from src.agents.claim_assistant import review
                    response = review(f"Review claim {claim_id}. Check its policy coverage and provide an indicative repair estimate.")
                    st.markdown("#### Gemini preliminary explanation")
                    st.write(response.get("answer", ""))
                    if response.get("tool_trace"):
                        with st.expander("Tool calls"):
                            show_table(response["tool_trace"], "Tool details")
        except Exception as exc:
            st.error(f"Unable to complete assessment: {exc}")

with agents_tab:
    st.subheader("Supervisor-Based Multi-Agent Workflow")
    st.caption("Gemini selects the Knowledge, Claims, or Gemini Tool specialist.")
    question = st.text_input("Request", "Review clm1004 and provide an indicative repair estimate")
    if st.button("Run workflow", type="primary"):
        if not question.strip():
            st.warning("Enter a request.")
        else:
            try:
                from src.workflow.day36 import run_workflow
                with st.spinner("Routing request..."):
                    result = run_workflow(question, session_id=st.session_state.session_id)
                st.success(f"Selected agent: {result.get('agent_used', result.get('route', 'unknown'))}")
                st.markdown(result.get("answer", "No answer returned."))
                if result.get("citations"):
                    show_table(result["citations"], "Sources")
                if result.get("tool_trace"):
                    with st.expander("Tool calls"):
                        show_table(result["tool_trace"], "Tool details")
            except Exception as exc:
                st.error(f"Workflow failed: {exc}")
