from src.agent.nodes import route_question


questions = [
    "What percentage of participants had advanced liver fibrosis?",

    "Compare the relationship between asprosin and "
    "sarcopenia with liver fibrosis.",

    "Which genetic variants are associated with liver fibrosis?",

    "Compare the prevalence of liver fibrosis "
    "across different studies.",
]


def main():
    for question in questions:

        result = route_question({
            "question": question
        })

        print("=" * 70)
        print(f"Question: {question}")
        print(f"Strategy: {result['strategy']}")
        print(f"Reason: {result['routing_reason']}")


if __name__ == "__main__":
    main()