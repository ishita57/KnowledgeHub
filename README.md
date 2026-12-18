# KnowledgeHub: AI-Powered Insurance Claims Assistant

## Project Overview

KnowledgeHub is a local demonstration application for supporting preliminary motor-insurance claim review. It combines policy-document retrieval with structured claim and policy records, Google Gemini, and LangGraph workflows. Its responses help a claims officer locate supporting policy information, inspect claim status, and obtain indicative repair estimates. They do **not** constitute a final coverage determination, claim approval, or payout authorization.

The application exposes its capabilities through a Streamlit interface. The demo uses the `claims_officer` role and distinguishes retrieved policy evidence from structured claim data.

### Main capabilities

- Ingest insurance PDFs and index searchable passages with metadata.
- Answer policy and procedure questions using retrieval-augmented generation (RAG) and source citations.
- Restrict retrieval by role and maintain short-term conversation context.
- Look up claims and policy coverage, and calculate indicative repair estimates through tools.
- Route requests among specialist agents with a Gemini-based supervisor.
- Save and inspect LangGraph workflow state using checkpointing.
- Observe execution events with LangChain callbacks.
- Return safe, structured responses for invalid inputs and missing records.
- Run automated tests and evaluate RAG responses against an existing golden-question set.

## Implementation Overview

1. **Document Ingestion and Vector Database:** PDF ingestion, metadata validation, chunking, Gemini embeddings, and ChromaDB.
2. **Retrieval-Augmented Generation (RAG):** Dense, BM25, and hybrid retrieval, RAG answers, and citations.
3. **Role-Based Access and Conversation Memory:** Role filtering and short-term session memory.
4. **Tool Calling and Structured Claim Processing:** Claim lookup, policy coverage, repair estimates, and Gemini tool calling.
5. **Multi-Agent Architecture:** Gemini supervisor, Knowledge/Claims/Gemini Tool specialists, and LangGraph routing.
6. **Workflow Checkpointing:** LangGraph checkpointing with `InMemorySaver` and thread IDs.
7. **Callbacks:** LangChain callbacks.
8. **Error Handling and Reliability:** Input and tool failure handling with safe error codes.
9. **Testing and Evaluation:** Golden dataset, answer and citation evaluation, and Pytest.

## Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Programming language | Python | Application logic and integrations |
| Interface | Streamlit | Interactive local demo |
| Language model | Google Gemini via LangChain | Answer generation, routing, and tool calling |
| Embeddings | Gemini embeddings | Semantic representation of document chunks |
| Vector store | ChromaDB | Storage and dense retrieval of document chunks |
| Keyword retrieval | BM25 | Lexical retrieval |
| Agent orchestration | LangGraph | Supervisor and specialist workflow |
| Session state | Short-term application context | Conversation continuity |
| Checkpointing | LangGraph `InMemorySaver` | Save and inspect workflow state in the running process |
| Observability | LangChain `BaseCallbackHandler` | Execution callbacks |
| Tests | Pytest | Automated verification |
| Evaluation data | JSON golden questions | Expected facts, sources, and abstention cases |

## Architecture

```text
Streamlit interface
       |
       +--> Ask Gemini / Search documents --> RAG pipeline
       |                                        |
       |                                  PDF chunks + metadata
       |                                        |
       |                               BM25 + ChromaDB retrieval
       |                                        |
       |                               Gemini answer + citations
       |
       +--> Review Claim --> Structured claim/policy tools
       |
       +--> Multi-Agent Workflow --> Gemini Supervisor
       |                                  |       |       |
       |                               Knowledge Claims Gemini Tool
       |                                  Agent    Agent     Agent
       |
       +--> Checkpoint Demo --> LangGraph saved state
       +--> Callback Demo --> Execution events
       +--> Error Handling Demo --> Validated responses
       +--> Evaluation Demo --> Golden-question checks
```

The document pipeline and structured-data tools serve different purposes. RAG grounds policy explanations in indexed documents; tools retrieve individual claim records, check policy conditions, and estimate repairs from structured inputs. The supervisor selects the specialist appropriate to the request.

## 1. Document Ingestion and Vector Database

### Purpose

Insurance information is distributed across policy wording, claims procedures, exclusions, and historical examples. Ingestion turns these documents into searchable passages so that the assistant can cite relevant evidence rather than rely only on model memory.

### Processing pipeline

1. **Load PDF documents.** Read source material from the project's document collection.
2. **Extract text.** Convert pages into text suitable for indexing.
3. **Split into chunks.** Break long text into manageable passages for retrieval and model context.
4. **Attach metadata.** Preserve identifiers such as `document_id`, `page`, and `chunk_id` for traceability.
5. **Generate embeddings.** Use Gemini embeddings to encode passage meaning.
6. **Store in ChromaDB.** Save embeddings, text, and metadata for later semantic search.

A retrieved citation may look like:

```json
{
  "document_id": "POL-001",
  "page": 1,
  "chunk_id": "POL-001-chunk-0"
}
```

Metadata matters because it connects a generated answer to a particular document passage. Re-ingesting documents may require rebuilding or refreshing the local vector collection so retrieval reflects the current source files.

## 2. Retrieval-Augmented Generation (RAG)

### Purpose

RAG retrieves relevant passages before Gemini produces an answer. It reduces dependence on general model knowledge and enables document-level citations.

### Retrieval approaches

- **Dense retrieval:** Compares the semantic meaning of the question and embedded passages. Useful when the question paraphrases policy wording.
- **BM25 keyword retrieval:** Scores overlapping terms. Useful for exact insurance terminology, document labels, and procedural phrases.
- **Hybrid retrieval:** Combines semantic and keyword evidence so either type of match can contribute relevant context.

### Answer generation

1. Receive a user question.
2. Retrieve relevant chunks with the selected retrieval method.
3. Pass the retrieved context and question to Gemini.
4. Generate a response grounded in the available passages.
5. Return citations identifying the supporting chunks.

For example, a question about comprehensive motor cover can produce an explanation of accidental own damage, theft, or fire, with citations to policy passages. Coverage statements remain subject to the actual policy terms, exclusions, deductibles, and incident details.

### Citation handling

Answers may refer to passage numbers such as `[1]` or `[3]`; the displayed source objects include `document_id`, `page`, and `chunk_id`. Combined citation notation such as `[1, 3]` is normalized into individually detectable references. Citation formatting and citation correctness are separate concerns: the presence of a citation does not by itself prove that the cited passage supports the sentence.

### Limitations

RAG quality depends on PDF extraction, chunk boundaries, retrieval results, and generated wording. Missing or irrelevant passages can lead to incomplete answers. Policy questions without sufficient evidence should not receive invented details.

## 3. Role-Based Access and Conversation Memory

### Role-based retrieval

The retrieval layer uses role information to restrict which documents or passages can be accessed. The local demo operates as `claims_officer`. Role checks belong in retrieval, not just in the displayed UI, so restricted material is not passed to the model as context.

### Short-term session context

A session identifier allows follow-up questions to retain relevant conversational context. For example, after asking about a claim, the next question can refer to the same topic within the active session. Session context is limited to the application's short-term workflow; the project does not implement a separate long-term user-memory system.

### Practical considerations

- Pass the role and session identifier consistently to RAG calls.
- Keep access control active for both initial and follow-up retrieval.
- Treat session context as conversational assistance, not as an authoritative claims database.

## 4. Tool Calling and Structured Claim Processing

### Purpose

Some claim questions require exact structured data rather than document search. Gemini can select tools, while Python functions perform deterministic lookups and calculations.

### Claim details lookup

The claim lookup tool reads structured claim records and returns fields such as claim status, incident description, date, vehicle type, and linked policy. For the demonstration record `CLM-1004`, the status is `under_review`.

### Policy coverage lookup

The policy tool checks information such as the policy identifier, incident date, and damage category against structured policy and coverage rules. For `CLM-1004`, the example policy is `POLICY-5004`; the preliminary coverage outcome is `needs_review`. This is not a final coverage decision.

### Indicative repair estimate

The estimation tool uses structured repair-rate information to produce a preliminary cost breakdown. The demonstrated estimate for `CLM-1004` is:

| Component | Indicative amount |
|---|---:|
| Parts | INR 20,500 |
| Labour | INR 4,500 |
| Tax | INR 4,500 |
| **Total** | **INR 29,500** |

This estimate excludes applicable deductibles or depreciation and is not a settlement amount.

### Tool behavior

- Structured tools return results that can be checked independently of the LLM's wording.
- Claim and policy identifiers are normalized to support common input variations.
- Tool execution logs record success or errors, including error codes.
- Missing records return a defined error rather than fabricated claim information.

Structured data is stored under `data/structured_data/`, including claim, policy, coverage-rule, and rate-card JSON files.

## 5. Multi-Agent Architecture

### Purpose

Instead of forcing one prompt to handle every task, the workflow routes requests to specialists. A Gemini-based supervisor interprets the request and selects an appropriate agent.

### Agents

| Agent | Responsibility |
|---|---|
| **Gemini Supervisor** | Selects the specialist route for a user request |
| **Knowledge Agent** | Answers document-based questions through RAG and citations |
| **Claims Agent** | Retrieves claim details and preliminary policy information |
| **Gemini Tool Agent** | Uses tool calling for multi-step claim review and repair estimation |

### Workflow

```text
User request
    |
Gemini Supervisor
    |
    +--> Knowledge Agent --> Retrieved passages --> Cited answer
    |
    +--> Claims Agent --> Claim/policy tools --> Claim status or coverage
    |
    +--> Gemini Tool Agent --> Tool calls --> Preliminary review / estimate
    |
Consolidated response in Streamlit
```

For example:

- “What does comprehensive motor insurance cover?” routes to the **Knowledge Agent**.
- “What is the status of CLM-1004?” routes to the **Claims Agent**.
- “Review CLM-1004 and provide an indicative repair estimate” routes to the **Gemini Tool Agent**.

Routing is LLM-driven, so the selected route should be verified through tests and example prompts. The workflow retains the existing RAG and business tools rather than duplicating their implementations.

## 6. Workflow Checkpointing

### Purpose

LangGraph checkpointing stores workflow state associated with a thread. This enables the application to inspect the state of a completed workflow execution and reuse that state within the running process.

### Implementation

- `InMemorySaver` acts as the checkpointer.
- A unique **thread ID** identifies a workflow instance.
- The workflow records state fields such as the question, role, session ID, route, answer, and selected agent.
- The application retrieves the saved state using the same thread ID.

An example saved state contains:

```json
{
  "question": "What is the status of CLM-1004?",
  "role": "claims_officer",
  "route": "claims",
  "answer": "CLM-1004: status under_review; coverage needs_review (preliminary).",
  "agent_used": "claims"
}
```

The actual state also includes a session identifier. This checkpointing demonstration does **not** include human approval or an interrupt/resume review process. Because the checkpointer is in memory, saved checkpoints do not survive an application-process restart.

## 7. Callbacks

### Purpose

Callbacks make workflow execution observable without changing the final answer. The implementation uses a LangChain callback handler to capture events generated while LangGraph and the language model run.

### Captured events

Typical events include:

```text
Chain started
Chat model started
LLM finished
Chain finished
```

Multiple chain start/end events are expected because a graph execution contains multiple operations. The Callback Demo displays the selected agent, its answer, and the collected event list.

Direct Python tool calls may appear in application logs without generating LangChain `Tool started` or `Tool finished` callback events. Tool logs and callback events therefore provide complementary, not identical, visibility.

## 8. Error Handling and Reliability

### Purpose

The assistant should fail predictably when a request is invalid, a claim is missing, or an external service is temporarily unavailable.

### Implemented cases

| Situation | Behavior |
|---|---|
| Empty request | `INVALID_INPUT`: ask the user to enter a request |
| Unknown claim, such as `CLM-9999` | `CLAIM_NOT_FOUND`: claim not found |
| Valid claim, such as `CLM-1004` | Return claim information and preliminary status |
| Workflow or model failure | Return a safe error response rather than fabricated results |

The safe review interface returns structured fields such as `ok`, `error_code`, `answer`, and, for successful agent responses, `agent_used`.

### External API errors

Gemini may occasionally return temporary service errors, such as HTTP 503. The Google client can retry some transient failures automatically. A successful retry is not evidence that the application implemented its own retry mechanism. Persistent errors should be surfaced safely.

## 9. Testing and Evaluation

Pytest verifies individual components and workflow behavior. The RAG evaluator reuses the existing `evaluation/rag_golden_questions.json` rather than generating another dataset. Its 20 questions include expected source IDs, answer facts, and unanswerable cases.

The current evaluator checks literal expected phrases, required source IDs, and abstention behavior. Its recorded baseline was **5/20** under strict matching. This is an exact-match evaluation result, **not** a validated measure of semantic answer accuracy. Equivalent wording may be scored as incorrect; source mismatches still require separate inspection.

## Project Structure

The following lists the main known project locations; existing helper modules and source-document directories remain part of the project.

```text
KnowledgeHub/
|-- frontend.py
|-- README.md
|-- requirements.txt
|-- .env                         # local credentials; do not commit
|-- src/
|   |-- rag/
|   |   `-- chain.py
|   |-- agents/
|   `-- workflow/
|       |-- day36.py
|       |-- day37.py
|       |-- day38.py
|       |-- day39.py
|       `-- day40.py
|-- data/
|   `-- structured_data/
|       |-- claims.json
|       |-- policies.json
|       |-- coverage_rules.json
|       `-- rate_card.json
|-- evaluation/
|   `-- rag_golden_questions.json
|-- notebooks/
`-- tests/
```

Module filenames retain their existing names for compatibility; the documentation sections use topic names instead of implementation-day labels.

## Installation and Execution

Run these commands from the KnowledgeHub project root in the **VS Code PowerShell terminal**.

### 1. Activate the existing environment

```powershell
.\.venv\Scripts\Activate.ps1
```

If the environment has not yet been created:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Configure Gemini access

Keep the Gemini API key in the project's local `.env` using the variable name expected by the existing integration. Do not include the key in the README, source control, screenshots, or shared ZIPs.

### 4. Start the frontend

```powershell
streamlit run frontend.py
```

The application provides modes for Gemini questions, document search, claim review, multi-agent execution, checkpoint inspection, callbacks, error handling, and evaluation.

### 5. Run notebook demonstrations

Open the notebook in VS Code, select the project's `.venv` Python kernel, and choose **Run All**. Run notebooks from the project or notebooks directory so the included project-root import logic can locate `src`.

### 6. Run automated tests

```powershell
python -m pytest tests/ -v
```

To run a focused test file, use its existing filename, for example:

```powershell
python -m pytest tests/test_day40.py -v
```

### 7. Run evaluation

Select **Evaluation Demo** in Streamlit, or run the evaluation notebook. The evaluator reads the existing golden questions and reports per-question results. Evaluation invokes the RAG pipeline and may require multiple Gemini API calls.

## Demonstration Scenarios

| Scenario | Example request | Expected behavior |
|---|---|---|
| Policy question | What does comprehensive motor insurance cover? | Knowledge Agent answer with policy citations |
| Claim lookup | What is the status of CLM-1004? | Claims Agent reports `under_review` |
| Preliminary review | Review CLM-1004 and estimate repair costs | Gemini Tool Agent uses structured tools and shows INR 29,500 indicative estimate |
| Saved state | What is the status of CLM-1004? | Checkpoint Demo saves and retrieves route and answer |
| Callbacks | What is the status of CLM-1004? | Callback Demo shows execution events |
| Missing claim | Review CLM-9999 | `CLAIM_NOT_FOUND` |
| Invalid input | Empty request | `INVALID_INPUT` |
| Evaluation | Run existing golden questions | Per-question fact, source, and abstention checks |

## Scope and Responsible Use

KnowledgeHub is a preliminary assessment and information-retrieval demonstration. A `needs_review` coverage status means further inspection and policy verification are required. Repair figures are indicative. The system does not make binding coverage decisions, authorize payments, or replace an insurance claims professional's review.
