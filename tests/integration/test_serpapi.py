import requests

from src.settings import get_required_env


SERPAPI_URL = "https://serpapi.com/search.json"


def main():

    query = "GDF-15 liver fibrosis scientific studies"

    params = {
        "engine": "google",
        "q": query,
        "api_key": get_required_env("SERPAPI_KEY"),
        "num": 5,
        "hl": "en",
    }

    response = requests.get(
        SERPAPI_URL,
        params=params,
        timeout=30,
    )

    response.raise_for_status()

    data = response.json()

    if data.get("error"):
        raise RuntimeError(data["error"])

    results = data.get("organic_results", [])

    print(f"Query: {query}")
    print(f"Results: {len(results)}")

    for result in results[:5]:

        print("=" * 70)

        print(f"Title: {result.get('title')}")
        print(f"URL: {result.get('link')}")
        print(f"Snippet: {result.get('snippet')}")


if __name__ == "__main__":
    main()