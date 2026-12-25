import json
import urllib.request

from benchmark import load, input_for, evaluate, FIELDS


def ollama(q, chunks, model="ministral-3:8b"):

    system = (
        "Extract only facts supported by the supplied context. "
        "Return a JSON object with exactly these fields: "
        "status, entity, parameter, value, unit, chunk_id, evidence. "
        "Use status 'reported' or 'not_reported'. "
        "Copy the requested entity and parameter identifiers. "
        "Convert compatible units when necessary. "
        "If not reported, return null for value, unit, "
        "chunk_id and evidence. "
        "Copy the supporting evidence exactly from the context. "
        "Do not invent information."
    )

    user = json.dumps({
        "task": q,
        "context": [
            {"id": c["id"], "text": c["text"]}
            for c in chunks
        ]
    })

    body = {
        "model": model,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0,
            "num_ctx": 4096,
            "num_predict": 350
        },
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user}
        ]
    }

    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/chat",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        payload = json.load(response)

    answer = json.loads(payload["message"]["content"])

    if not isinstance(answer, dict) or set(answer) != set(FIELDS):
        raise ValueError("Unexpected response schema")

    return answer, payload["model"]


if __name__ == "__main__":
    corpus = load("corpus")
    cases = load("benchmark")

    case = next(c for c in cases if c["id"] == "W04")

    answer, model = ollama(input_for(case), corpus)

    print("Model:", model)
    print("LLM response:")
    print(json.dumps(answer, indent=2))
    print("Evaluation:")
    print(json.dumps(evaluate(case, answer, corpus), indent=2))
