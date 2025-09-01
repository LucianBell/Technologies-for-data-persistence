import threading
import time
import sys
import requests
import uvicorn
from main import app

API_URL = "http://127.0.0.1:8000"

def start_api():
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="critical",
        reload=False,
    )
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    while not server.started:
        if server.should_exit:
            raise RuntimeError("API failed to start.")
        time.sleep(0.05)

    return server, thread


def _parse_bool(s: str) -> bool:
    s = s.strip().lower()
    if s in {"y", "yes", "true", "1"}:
        return True
    if s in {"n", "no", "false", "0"}:
        return False
    raise ValueError("Please type yes/no, y/n, true/false, or 1/0.")


def search_menu():
    while True:
        print("\n=== Search bands by field ===")
        print("1. name")
        print("2. genre")
        print("3. origin_city")
        print("4. country")
        print("5. metal_god")
        print("6. member (membros_atuais contains)")
        print("7. anoFormacao")
        print("0. Back")

        try:
            choice = int(input("> ").strip())
        except ValueError:
            print("Choose a number between 0 and 7.")
            continue

        if choice == 0:
            return

        try:
            if choice == 1:
                val = input("name: ").strip()
                resp = requests.get(f"{API_URL}/name/{val}")
            elif choice == 2:
                val = input("genre: ").strip()
                resp = requests.get(f"{API_URL}/genre/{val}")
            elif choice == 3:
                val = input("origin_city: ").strip()
                resp = requests.get(f"{API_URL}/origin_city/{val}")
            elif choice == 4:
                val = input("country: ").strip()
                resp = requests.get(f"{API_URL}/country/{val}")
            elif choice == 5:
                val = input("metal_god (y/n): ")
                flag = _parse_bool(val)
                resp = requests.get(f"{API_URL}/metal_god/{str(flag).lower()}")
            elif choice == 6:
                val = input("member (exact, case-insensitive): ").strip()
                resp = requests.get(f"{API_URL}/member/{val}")
            elif choice == 7:
                val = int(input("anoFormacao (year): ").strip())
                resp = requests.get(f"{API_URL}/anoFormacao/{val}")
            else:
                print("Invalid option.")
                continue

            print(resp.json())
        except Exception as e:
            print(f"Search error: {e}")


def menu_loop():
    avl_options = range(0, 7)

    while True:
        print("\n=== Lucian Bellini's App - MongoDB - Band Document ===")
        print("Choose option:")
        print("0. Quit")
        print("1. See all documents")
        print("2. Create document")
        print("3. Get document by id")
        print("4. Update document")
        print("5. Delete document")
        print("6. Search by field")

        try:
            option = int(input("> ").strip())
        except ValueError:
            print("Please type a number between 0 and 6.")
            continue

        if option not in avl_options:
            print("Option not available. Try again.")
            continue

        try:
            if option == 0:
                print("👋 Shutting down service. Bye bye!")
                sys.exit(0)

            if option == 1:
                resp = requests.get(f"{API_URL}/")
                print(resp.json())

            elif option == 2:
                name = input("Enter band name: ")
                genre = input("Enter band genre: ")
                origin_city = input("Enter origin city: ")
                country = input("Enter country: ")
                metal_god = _parse_bool(input("Is this a metal god? (y/n): "))
                membros_atuais = input("Enter current members (comma separated): ").split(",")
                membros_atuais = [m.strip() for m in membros_atuais if m.strip()]
                anoFormacao = int(input("Enter formation year: "))

                payload = {
                    "name": name,
                    "genre": genre,
                    "origin_city": origin_city,
                    "country": country,
                    "metal_god": metal_god,
                    "membros_atuais": membros_atuais,
                    "anoFormacao": anoFormacao,
                }
                resp = requests.post(f"{API_URL}/", json=payload)
                print(resp.json())

            elif option == 3:
                band_id = input("Enter band ID: ")
                resp = requests.get(f"{API_URL}/{band_id}")
                print(resp.json())

            elif option == 4:
                band_id = input("Enter band ID to update: ")
                name = input("Enter new band name: ")
                genre = input("Enter new band genre: ")
                origin_city = input("Enter new origin city: ")
                country = input("Enter new country: ")
                metal_god = _parse_bool(input("Is this a metal god? (y/n): "))
                membros_atuais = input("Enter new current members (comma separated): ").split(",")
                membros_atuais = [m.strip() for m in membros_atuais if m.strip()]
                anoFormacao = int(input("Enter new formation year: "))

                payload = {
                    "name": name,
                    "genre": genre,
                    "origin_city": origin_city,
                    "country": country,
                    "metal_god": metal_god,
                    "membros_atuais": membros_atuais,
                    "anoFormacao": anoFormacao,
                }
                resp = requests.put(f"{API_URL}/{band_id}", json=payload)
                print(resp.json())

            elif option == 5:
                band_id = input("Enter band ID to delete: ")
                resp = requests.delete(f"{API_URL}/{band_id}")
                print(resp.json())

            elif option == 6:
                search_menu()

        except Exception as e:
            print(f"Error while calling API: {e}")


def main():
    try:
        start_api()
        print("ℹ️ API is up at http://127.0.0.1:8000")
    except Exception as e:
        print(f"Could not start API: {e}")
        sys.exit(1)

    menu_loop()


if __name__ == "__main__":
    main()
