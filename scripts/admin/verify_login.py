"""Live local API smoke test; creates and revokes a real session, no research calls."""
from getpass import getpass
import httpx

def main():
    with httpx.Client(base_url="http://127.0.0.1:8000", headers={"Origin":"http://127.0.0.1:5173"}, timeout=30) as client:
        assert client.get("/api/v1/auth/me").status_code == 401
        assert client.get("/api/v1/articles").status_code == 401
        email = input("Account email: ")
        password = getpass("Password: ")
        response = client.post("/api/v1/auth/login", json={"email":email,"password":password})
        assert response.status_code == 200, f"Login failed: {response.status_code}"
        try:
            me = client.get("/api/v1/auth/me")
            assert me.status_code == 200
            role = me.json()["role"]
            assert client.get("/api/v1/articles", params={"page_size":1}).status_code == 200
            # Invalid payload ensures no ingestion service is invoked.
            assert client.post("/api/v1/ingestion/article", json={}).status_code == (422 if role == "admin" else 403)
            print(f"Login, session and role checks passed ({role}).")
        finally:
            assert client.post("/api/v1/auth/logout").status_code == 200
        assert client.get("/api/v1/auth/me").status_code == 401
        print("Logout verified.")
if __name__ == "__main__":
    main()
