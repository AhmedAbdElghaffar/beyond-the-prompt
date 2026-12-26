# Appendix D — Glossary

Short definitions in the sense used in this book. Chapter numbers point to the full explanation.

| Term | Meaning |
|---|---|
| **ADR** | Architecture Decision Record: context, decision, rejected alternatives, consequences. (Ch. 9) |
| **Agent** | A program in which an LLM chooses actions (tool calls) in a loop until a goal or a stop condition is reached. (Ch. 4) |
| **Agent harness / runtime** | Software that runs agents for people: loop, tools, memory, skills, sandbox, API. The labs use Hermes Agent. (Ch. 4, 7) |
| **Agent instance / profile** | One configured agent in a harness (identity instructions, skills, memory, tools, sandbox, key), usually per team or customer. (Ch. 7) |
| **AI platform admin** | The person who runs a company's AI platform: front end, harness, models, access, onboarding, incidents. (Ch. 1, 7) |
| **Attention** | The Transformer mechanism that lets each token weigh information from other tokens in the context. (Ch. 2) |
| **BM25** | Keyword ranking function; strong for exact terms, IDs and codes. (Ch. 5) |
| **Chunking** | Splitting documents into retrievable pieces, ideally along structure. (Ch. 5) |
| **Context window** | Maximum tokens one request can hold (input plus output). (Ch. 2) |
| **Embedding** | A vector representing meaning; similar texts get nearby vectors. (Ch. 2, 5) |
| **Eval / golden set** | A fixed set of inputs with expected results or grading criteria, used to measure and regression-test an AI system. (Ch. 6) |
| **FDE** | Forward Deployed Engineer. (Ch. 1, 9) |
| **Fine-tuning, LoRA, QLoRA** | Further training of model weights on your data; LoRA/QLoRA train small adapters instead of all weights. (Ch. 6) |
| **Model gateway** | Service between clients and model providers: aliases, routing, fallback, auth, usage logs. (Ch. 7) |
| **Guardrail** | A deterministic or model-based check on inputs, outputs or tool calls. (Ch. 8) |
| **Hallucination** | Fluent output not supported by sources or facts; measured as faithfulness/groundedness. (Ch. 5, 6) |
| **Hosted vs open-weight model** | Hosted: used through a provider's API; weights not available. Open-weight: weights can run on your hardware under a license. (Ch. 2) |
| **Hybrid search** | Combining keyword and vector results, e.g. with reciprocal rank fusion. (Ch. 5) |
| **Inference engine** | Software that runs models efficiently: Ollama (simple), vLLM (high throughput). (Ch. 7) |
| **KV cache** | Stored attention keys and values of past tokens; speeds generation and uses GPU memory per concurrent request. (Ch. 2, 7) |
| **LLM-as-a-judge** | A model grading outputs against a rubric; must be calibrated against human labels. (Ch. 6) |
| **MCP** | Model Context Protocol: an open protocol through which AI hosts (harnesses, chat front ends, IDEs) connect to servers that expose tools, resources and prompts. (Ch. 4) |
| **MCP host / client / server** | Host: the AI application; client: its connection to one server; server: the program exposing tools/resources/prompts, often over data. (Ch. 4) |
| **OIDC / SSO** | OpenID Connect, the identity layer on OAuth 2.0 used for single sign-on. (Ch. 8) |
| **OpenAI-compatible API** | The common HTTP API shape (`/v1/chat/completions`, `/v1/models`) many servers, gateways and harnesses implement. (Ch. 7) |
| **Orchestrator** | A component that receives a request, decides which agents or tools handle it, and combines results. Chapter 11 uses the supervisor pattern. (Ch. 4, 11) |
| **Prompt injection** | Instructions hidden in data (documents, web pages, tool output) that try to make the model act against the user or operator. (Ch. 4, 5, 8) |
| **Policy engine (PDP / PEP)** | Policy decision point: code that evaluates policies (e.g. OPA, Cedar) against user, tenant and data attributes. Policy enforcement points (gateways) apply its decisions. (Ch. 8, 11) |
| **Quantization** | Storing weights with fewer bits to save memory, with some quality loss. (Ch. 2) |
| **RAG** | Retrieval-Augmented Generation: retrieve sources, then generate an answer grounded in them. (Ch. 5) |
| **RBAC** | Role-Based Access Control. (Ch. 8) |
| **Reranker** | A model that re-scores retrieved candidates for better precision. (Ch. 5) |
| **Sandbox** | An isolated environment (e.g. a container) for an agent's code and command execution. (Ch. 7, 8) |
| **Scoped token** | A short-lived signed access token stating one tenant, one user, the allowed scopes, audience and expiry; issued after a policy decision and verified at every enforcement point. (Ch. 11) |
| **Skill** | A reusable instruction package (procedure, references, scripts) that an agent loads when relevant. (Ch. 4, 7) |
| **Structured output** | Constraining model output to a schema for reliable parsing. (Ch. 4) |
| **System prompt / identity instructions** | Operator instructions with priority over user messages (in Hermes: the SOUL file). (Ch. 4, 7) |
| **Supervisor agent** | An entry agent that plans a request and delegates parts to specialist agents, then combines the results; it decides no access itself. (Ch. 11) |
| **TCO** | Total cost of ownership: hardware, energy, people, licenses and API usage over time. (Ch. 10) |
| **Temperature** | Sampling parameter; higher means more random choices. (Ch. 2) |
| **Tenancy model (pool / bridge / silo)** | How much a multi-tenant platform shares between tenants: everything shared with tenant tags (pool), shared compute with per-tenant storage (bridge), or fully separate deployments (silo). (Ch. 11) |
| **Token** | The unit a model reads and writes; cost and limits are counted in tokens. (Ch. 2) |
| **Token exchange** | OAuth 2.0 flow (RFC 8693) in which a service trades a token for a new, usually narrower one for a downstream call. (Ch. 11) |
| **Tool calling** | The model returns a structured request to call a function; the application executes it and returns the result. (Ch. 4) |
| **Tool gateway** | The enforcement point between a supervisor and agents or tools: verifies tokens and scopes, enforces limits and logs every call. (Ch. 11) |
| **Traceability** | Documented links between requirements, design, code, tests and evidence. (Ch. 3, 5, 6) |
| **Vector database** | A store that indexes embeddings for similarity search with metadata filters. (Ch. 5) |
| **VRAM** | GPU memory; must hold weights, KV cache and overhead. (Ch. 2, 7) |
