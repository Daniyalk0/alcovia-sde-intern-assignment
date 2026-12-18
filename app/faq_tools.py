from app.errors import ToolError
from app.storage import storage


def search_faqs(caller_id: str, role: str, args: dict) -> dict:
    query = args.get("query")

    if not isinstance(query, str) or not query.strip():
        raise ToolError("invalid_request", "'query' is required.")

    query_words = set(query.lower().split())

    results = []

    for faq in storage.get("faqs"):
        audience = faq.get("audience", [])

        # Never expose internal FAQs to teens or parents.
        if role != "coach" and "internal" in audience:
            continue

        searchable = (
            str(faq.get("question", "")) + " " + str(faq.get("answer", ""))
        ).lower()

        matches = query_words.intersection(searchable.split())

        if matches:
            results.append(
                {
                    "faq_id": faq.get("faq_id"),
                    "question": faq.get("question"),
                    "answer": faq.get("answer"),
                    "updated_at": faq.get("updated_at"),
                }
            )

    return {"results": results}
