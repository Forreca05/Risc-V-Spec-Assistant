from search import search

def build_prompt(question, results):
    prompt = ""
    for number, result in enumerate(results, start=1):
        section = result["section"]
        path = " > ".join(section["path"]) + "\n"
        text = result["section"]["text"]
        prompt += (f"[{number}] {path}{text}\n\n")
    return prompt

if __name__ == "__main__":
    question = "What does csrrw do?"
    print(build_prompt(question, search(question, 5)))