import threading
import time
import sys
import requests
import uvicorn
from main import app
from datetime import datetime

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


def _input_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt).strip())
        except ValueError:
            print("Please enter a valid number.")


def _input_int(prompt: str) -> int:
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Please enter a valid integer.")


def _print_response(resp: requests.Response):
    try:
        print(resp.json())
    except Exception:
        print(resp.status_code, resp.text)


def items_search_menu():
    while True:
        print("\n=== Search items by field ===")
        print("1. name")
        print("2. category")
        print("3. brand")
        print("4. value (with operation_mode)")
        print("5. quantity (with operation_mode)")
        print("0. Back")

        try:
            choice = int(input("> ").strip())
        except ValueError:
            print("Choose a number between 0 and 5.")
            continue

        if choice == 0:
            return

        try:
            if choice == 1:
                val = input("name: ").strip()
                resp = requests.get(f"{API_URL}/name/{val}")
            elif choice == 2:
                val = input("category (exact value in array categoria): ").strip()
                resp = requests.get(f"{API_URL}/category/{val}")
            elif choice == 3:
                val = input("brand: ").strip()
                resp = requests.get(f"{API_URL}/brand/{val}")
            elif choice == 4:
                val = _input_float("value: ")
                mode = input("operation_mode (e|gt|gte|lt|lte): ").strip()
                resp = requests.get(f"{API_URL}/value/{val}", params={"operation_mode": mode})
            elif choice == 5:
                qty = _input_int("quantity: ")
                mode = input("operation_mode (e|gt|gte|lt|lte): ").strip()
                resp = requests.get(f"{API_URL}/quantity/{qty}", params={"operation_mode": mode})
            else:
                print("Invalid option.")
                continue

            _print_response(resp)
        except Exception as e:
            print(f"Search error: {e}")


def reviews_menu():
    while True:
        print("\n=== Reviews menu ===")
        print("1. Get item reviews")
        print("2. Add review")
        print("3. Delete review")
        print("4. Get latest reviews")
        print("5. Get reviews by user")
        print("0. Back")

        try:
            choice = int(input("> ").strip())
        except ValueError:
            print("Choose a number between 0 and 5.")
            continue

        if choice == 0:
            return

        try:
            if choice == 1:
                item_id = input("item_id: ").strip()
                resp = requests.get(f"{API_URL}/get_items_reviews/{item_id}")
                _print_response(resp)

            elif choice == 2:
                item_id = input("item_id: ").strip()
                usuario = input("usuario: ").strip()
                nota = _input_int("nota (int): ")
                comentario = input("comentario: ").strip()
                data_str = input("data (ISO 8601, blank for now): ").strip()
                if not data_str:
                    data_str = datetime.utcnow().isoformat()
                payload = {
                    "usuario": usuario,
                    "nota": nota,
                    "comentario": comentario,
                    "data": data_str
                }
                resp = requests.post(f"{API_URL}/reviews/{item_id}", json=payload)
                _print_response(resp)

            elif choice == 3:
                item_id = input("item_id: ").strip()
                usuario = input("usuario (exact match): ").strip()
                data_str = input("data (ISO 8601 exactly as stored): ").strip()
                resp = requests.delete(
                    f"{API_URL}/reviews/{item_id}",
                    params={"usuario": usuario, "data": data_str}
                )
                _print_response(resp)

            elif choice == 4:
                item_id = input("item_id: ").strip()
                limit = _input_int("limit: ")
                resp = requests.get(f"{API_URL}/reviews/{item_id}/latest", params={"limit": limit})
                _print_response(resp)

            elif choice == 5:
                item_id = input("item_id: ").strip()
                usuario = input("usuario: ").strip()
                resp = requests.get(f"{API_URL}/reviews/{item_id}/by_user", params={"usuario": usuario})
                _print_response(resp)

            else:
                print("Invalid option.")

        except Exception as e:
            print(f"Reviews error: {e}")


def ranking_menu():
    while True:
        print("\n=== Ranking menu ===")
        print("1. Best rated items")
        print("2. Worst rated items")
        print("0. Back")

        try:
            choice = int(input("> ").strip())
        except ValueError:
            print("Choose a number between 0 and 2.")
            continue

        if choice == 0:
            return

        try:
            limit = _input_int("limit (default 10): ")
            min_reviews = _input_int("min_reviews (default 1): ")
            if choice == 1:
                resp = requests.get(f"{API_URL}/ranking/best", params={"limit": limit, "min_reviews": min_reviews})
            elif choice == 2:
                resp = requests.get(f"{API_URL}/ranking/worst", params={"limit": limit, "min_reviews": min_reviews})
            else:
                print("Invalid option.")
                continue

            _print_response(resp)
        except Exception as e:
            print(f"Ranking error: {e}")


def inventory_menu():
    while True:
        print("\n=== Inventory menu ===")
        print("1. Change stock (delta)")
        print("2. Get item quantity")
        print("0. Back")

        try:
            choice = int(input("> ").strip())
        except ValueError:
            print("Choose a number between 0 and 2.")
            continue

        if choice == 0:
            return

        try:
            if choice == 1:
                item_id = input("item_id: ").strip()
                delta = _input_int("delta (positive or negative): ")
                resp = requests.patch(f"{API_URL}/stock/{item_id}", params={"delta": delta})
                _print_response(resp)
            elif choice == 2:
                item_id = input("item_id: ").strip()
                resp = requests.get(f"{API_URL}/get_quantity/{item_id}")
                _print_response(resp)
            else:
                print("Invalid option.")
        except Exception as e:
            print(f"Inventory error: {e}")


def bulk_insert_menu():
    print("\n=== Bulk insert Itens ===")
    n = _input_int("How many items to insert? ")
    items = []
    for i in range(n):
        print(f"\nItem #{i+1}")
        nome_item = input("nome_item: ").strip()
        categoria = [c.strip() for c in input("categoria (comma-separated): ").split(",") if c.strip()]
        marca_fabricante = input("marca_fabricante: ").strip()
        valor = _input_float("valor (float): ")
        quantidade_estoque = _input_int("quantidade_estoque (int): ")
        items.append({
            "nome_item": nome_item,
            "categoria": categoria,
            "marca_fabricante": marca_fabricante,
            "valor": valor,
            "quantidade_estoque": quantidade_estoque,
            "avaliacoes": []
        })
    resp = requests.post(f"{API_URL}/bulk", json=items)
    _print_response(resp)


def menu_loop():
    avl_options = range(0, 11)

    while True:
        print("\n=== Lucian Bellini's App - MongoDB - Itens ===")
        print("Choose option:")
        print("0. Quit")
        print("1. See all items")
        print("2. Create item")
        print("3. Get item by id")
        print("4. Update item")
        print("5. Delete item")
        print("6. Search (name/category/brand/value/quantity)")
        print("7. Inventory (stock change / get quantity)")
        print("8. Reviews (get/add/delete/latest/by_user)")
        print("9. Rankings (best/worst)")
        print("10. Bulk insert")

        try:
            option = int(input("> ").strip())
        except ValueError:
            print("Please type a number between 0 and 10.")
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
                _print_response(resp)

            elif option == 2:
                nome_item = input("nome_item: ").strip()
                categoria = [c.strip() for c in input("categoria (comma-separated): ").split(",") if c.strip()]
                marca_fabricante = input("marca_fabricante: ").strip()
                valor = _input_float("valor (float): ")
                quantidade_estoque = _input_int("quantidade_estoque (int): ")
                payload = {
                    "nome_item": nome_item,
                    "categoria": categoria,
                    "marca_fabricante": marca_fabricante,
                    "valor": valor,
                    "quantidade_estoque": quantidade_estoque,
                    "avaliacoes": []
                }
                resp = requests.post(f"{API_URL}/", json=payload)
                _print_response(resp)

            elif option == 3:
                item_id = input("item_id: ")
                resp = requests.get(f"{API_URL}/{item_id}")
                _print_response(resp)

            elif option == 4:
                item_id = input("item_id to update: ").strip()
                nome_item = input("nome_item: ").strip()
                categoria = [c.strip() for c in input("categoria (comma-separated): ").split(",") if c.strip()]
                marca_fabricante = input("marca_fabricante: ").strip()
                valor = _input_float("valor (float): ")
                quantidade_estoque = _input_int("quantidade_estoque (int): ")
                payload = {
                    "nome_item": nome_item,
                    "categoria": categoria,
                    "marca_fabricante": marca_fabricante,
                    "valor": valor,
                    "quantidade_estoque": quantidade_estoque,
                    "avaliacoes": []
                }
                resp = requests.put(f"{API_URL}/{item_id}", json=payload)
                _print_response(resp)

            elif option == 5:
                item_id = input("item_id to delete: ").strip()
                resp = requests.delete(f"{API_URL}/{item_id}")
                _print_response(resp)

            elif option == 6:
                items_search_menu()

            elif option == 7:
                inventory_menu()

            elif option == 8:
                reviews_menu()

            elif option == 9:
                ranking_menu()

            elif option == 10:
                bulk_insert_menu()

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
