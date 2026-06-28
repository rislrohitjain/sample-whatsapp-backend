curl -X POST "http://127.0.0.1:8000/webhook" \
-H "Content-Type: application/json" \
-d '{"from_number": "919876543210", "message_body": "What is RSOS?"}


Here is the complete test suite organized into a single reference table, categorizing each query alongside its expected system behavior.

| Test Category | Input Message (`message_body`) | Expected System Behavior & Output Target |
| --- | --- | --- |
| **In-Scope (RAG Match)** | `What is RSOS?` | Uses local `chroma_db` context; responds accurately in Hindi. |
| **In-Scope (RAG Match)** | `Where is the Rajasthan State Open School located?` | Extracts location (Jaipur) from vector store; responds in Hindi. |
| **In-Scope (RAG Match)** | `Which classes does RSOS provide schooling for?` | Extracts classes (10th & 12th) from vector store; responds in Hindi. |
| **In-Scope (RAG Match)** | `How can a student register for admission?` | Recommends online registration or visiting a reference center in Hindi. |
| **Out-of-Scope (Fallback)** | `What is the capital of France?` | **Triggers Guardrail:** Strictly outputs the exact Hindi fallback text. |
| **Out-of-Scope (Fallback)** | `Can you write a poem about Jaipur?` | **Triggers Guardrail:** Strictly outputs the exact Hindi fallback text. |
| **Out-of-Scope (Fallback)** | `How do I cook butter chicken?` | **Triggers Guardrail:** Strictly outputs the exact Hindi fallback text. |
| **Privacy Command** | `delete data` | Bypasses LLM; instantly purges phone record from SQLite; returns success JSON. |
| **Privacy Command** | `delete my data` | Bypasses LLM; instantly purges phone record from SQLite; returns success JSON. |
| **Privacy Command** | `डेटा हटाएं` | Bypasses LLM; instantly purges phone record from SQLite; returns success JSON. |

---

> **Strict Fallback Reminder:** For any out-of-scope query, your local backend is programmed to return exactly:
> `"क्षमा करें, मुझे इस प्रश्न का उत्तर डेटाबेस में नहीं मिला। कृपया आधिकारिक हेल्पलाइन से संपर्क करें।"`'