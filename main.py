import json
import os

FILE_PRODUCTS  = "products.json"
FILE_ORDERS    = "orders.json"
FILE_EMPLOYEES = "employees.json"


# ─── Файлы ──────────────────────────────────────────────────────

def load(filename):
    if not os.path.exists(filename):
        return []
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)

def save(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def next_id(items):
    return max((item["id"] for item in items), default=0) + 1

def ask_int(prompt):
    try:
        return int(input(prompt))
    except ValueError:
        print("  Ошибка: введите целое число.")
        return None

def ask_float(prompt):
    try:
        return float(input(prompt))
    except ValueError:
        print("  Ошибка: введите число.")
        return None


# ─── Товары ─────────────────────────────────────────────────────

def show_products(products):
    if not products:
        print("  Товаров нет.")
        return
    print(f"\n  {'ID':<4} {'Название':<22} {'Цена':>8}  {'Остаток':>8}")
    print("  " + "─" * 46)
    for p in products:
        low = "  ⚠" if p["stock"] <= 3 else ""
        print(f"  {p['id']:<4} {p['name']:<22} {p['price']:>7.2f}₽  {p['stock']:>5} шт.{low}")

def add_product(products):
    name = input("  Название: ").strip()
    if not name:
        print("  Название не может быть пустым.")
        return
    price = ask_float("  Цена (₽): ")
    stock = ask_int("  Количество на складе: ")
    if price is None or stock is None:
        return
    products.append({"id": next_id(products), "name": name, "price": price, "stock": stock})
    save(FILE_PRODUCTS, products)
    print(f"  ✓ Товар «{name}» добавлен.")

def edit_product(products):
    show_products(products)
    pid = ask_int("  ID товара: ")
    product = next((p for p in products if p["id"] == pid), None)
    if not product:
        print("  Товар не найден.")
        return
    name = input(f"  Новое название [{product['name']}]: ").strip()
    if name:
        product["name"] = name
    price = ask_float(f"  Новая цена [{product['price']}]: ")
    if price is not None:
        product["price"] = price
    stock = ask_int(f"  Новый остаток [{product['stock']}]: ")
    if stock is not None:
        product["stock"] = stock
    save(FILE_PRODUCTS, products)
    print("  ✓ Товар обновлён.")

def delete_product(products):
    show_products(products)
    pid = ask_int("  ID товара для удаления: ")
    product = next((p for p in products if p["id"] == pid), None)
    if not product:
        print("  Товар не найден.")
        return
    products.remove(product)
    save(FILE_PRODUCTS, products)
    print(f"  ✓ Товар «{product['name']}» удалён.")


# ─── Заказы ─────────────────────────────────────────────────────

def show_orders(orders):
    if not orders:
        print("  Заказов нет.")
        return
    for o in orders:
        print(f"\n  Заказ #{o['id']} | Клиент: {o['customer']} | Кассир: {o['cashier']} | Статус: {o['status']}")
        for item in o["items"]:
            total = item["qty"] * item["price"]
            print(f"    - {item['name']}: {item['qty']} шт. × {item['price']:.2f}₽ = {total:.2f}₽")
        print(f"    Итого: {o['total']:.2f}₽")

def create_order(products, orders, employees):
    if not products:
        print("  Сначала добавьте товары.")
        return
    customer = input("  Имя клиента: ").strip()
    if not customer:
        print("  Имя не может быть пустым.")
        return

    cashier = "—"
    if employees:
        show_employees(employees)
        eid = ask_int("  ID кассира (0 — без кассира): ")
        employee = next((e for e in employees if e["id"] == eid), None)
        if employee:
            cashier = employee["name"]

    items = []
    while True:
        show_products(products)
        raw = input("  ID товара (0 — завершить): ").strip()
        if raw == "0":
            break
        try:
            pid = int(raw)
        except ValueError:
            print("  Введите число.")
            continue
        product = next((p for p in products if p["id"] == pid), None)
        if not product:
            print("  Товар не найден.")
            continue
        if product["stock"] == 0:
            print("  Товар закончился на складе.")
            continue
        qty = ask_int(f"  Количество (в наличии: {product['stock']}): ")
        if qty is None or qty <= 0 or qty > product["stock"]:
            print("  Недопустимое количество.")
            continue
        product["stock"] -= qty
        items.append({"name": product["name"], "qty": qty, "price": product["price"]})
        print(f"  ✓ Добавлено: {product['name']} × {qty}")

    if not items:
        print("  Заказ пуст, отменён.")
        return

    total = sum(i["qty"] * i["price"] for i in items)
    order = {
        "id": next_id(orders),
        "customer": customer,
        "cashier": cashier,
        "items": items,
        "total": total,
        "status": "новый"
    }
    orders.append(order)
    save(FILE_PRODUCTS, products)
    save(FILE_ORDERS, orders)
    print(f"  ✓ Заказ #{order['id']} создан. Итого: {total:.2f}₽")

def change_order_status(orders):
    show_orders(orders)
    oid = ask_int("  ID заказа: ")
    order = next((o for o in orders if o["id"] == oid), None)
    if not order:
        print("  Заказ не найден.")
        return
    statuses = ["новый", "в работе", "выполнен", "отменён"]
    for i, s in enumerate(statuses, 1):
        print(f"  {i}. {s}")
    choice = ask_int("  Новый статус: ")
    if choice is None or not (1 <= choice <= len(statuses)):
        print("  Неверный выбор.")
        return
    order["status"] = statuses[choice - 1]
    save(FILE_ORDERS, orders)
    print(f"  ✓ Статус изменён на «{order['status']}».")


# ─── Сотрудники ─────────────────────────────────────────────────

def show_employees(employees):
    if not employees:
        print("  Сотрудников нет.")
        return
    print(f"\n  {'ID':<4} {'Имя':<20} {'Должность':<18} {'Зарплата':>10}")
    print("  " + "─" * 56)
    for e in employees:
        print(f"  {e['id']:<4} {e['name']:<20} {e['position']:<18} {e['salary']:>8.0f}₽")

def add_employee(employees):
    name = input("  Имя сотрудника: ").strip()
    if not name:
        print("  Имя не может быть пустым.")
        return
    position = input("  Должность: ").strip() or "Сотрудник"
    salary = ask_float("  Зарплата (₽): ")
    if salary is None:
        return
    employees.append({"id": next_id(employees), "name": name, "position": position, "salary": salary})
    save(FILE_EMPLOYEES, employees)
    print(f"  ✓ Сотрудник «{name}» добавлен.")

def fire_employee(employees):
    show_employees(employees)
    eid = ask_int("  ID сотрудника для увольнения: ")
    employee = next((e for e in employees if e["id"] == eid), None)
    if not employee:
        print("  Сотрудник не найден.")
        return
    employees.remove(employee)
    save(FILE_EMPLOYEES, employees)
    print(f"  ✓ Сотрудник «{employee['name']}» уволен.")


# ─── Отчёт ──────────────────────────────────────────────────────

def show_report(products, orders, employees):
    print("\n  ══ Склад ══")
    show_products(products)

    done = [o for o in orders if o["status"] == "выполнен"]
    revenue = sum(o["total"] for o in done)
    salary_total = sum(e["salary"] for e in employees)

    print(f"\n  ══ Финансы ══")
    print(f"  Выполнено заказов:  {len(done)}")
    print(f"  Общая выручка:      {revenue:.2f}₽")
    print(f"  Фонд зарплат:       {salary_total:.2f}₽")
    print(f"  Чистая прибыль:     {revenue - salary_total:.2f}₽")

    if done:
        sales_by_cashier = {}
        for o in done:
            cashier = o.get("cashier", "—")
            sales_by_cashier[cashier] = sales_by_cashier.get(cashier, 0) + o["total"]
        print(f"\n  ══ Продажи по кассирам ══")
        for cashier, total in sorted(sales_by_cashier.items(), key=lambda x: x[1], reverse=True):
            print(f"  {cashier:<22}  {total:.2f}₽")


# ─── Главное меню ───────────────────────────────────────────────

def print_menu():
    print("""
  ─── Товары ───────────────────
  1. Показать товары
  2. Добавить товар
  3. Редактировать товар
  4. Удалить товар

  ─── Заказы ───────────────────
  5. Показать заказы
  6. Создать заказ
  7. Изменить статус заказа

  ─── Сотрудники ───────────────
  8. Показать сотрудников
  9. Добавить сотрудника
  10. Уволить сотрудника

  ─── Отчёт ────────────────────
  11. Общий отчёт

  0. Выход""")

def main():
    products  = load(FILE_PRODUCTS)
    orders    = load(FILE_ORDERS)
    employees = load(FILE_EMPLOYEES)

    print("═══ Система управления магазином ═══")

    actions = {
        "1":  lambda: show_products(products),
        "2":  lambda: add_product(products),
        "3":  lambda: edit_product(products),
        "4":  lambda: delete_product(products),
        "5":  lambda: show_orders(orders),
        "6":  lambda: create_order(products, orders, employees),
        "7":  lambda: change_order_status(orders),
        "8":  lambda: show_employees(employees),
        "9":  lambda: add_employee(employees),
        "10": lambda: fire_employee(employees),
        "11": lambda: show_report(products, orders, employees),
    }

    while True:
        print_menu()
        choice = input("\n> ").strip()
        if choice == "0":
            print("До свидания!")
            break
        elif choice in actions:
            print()
            actions[choice]()
        else:
            print("  Неверный выбор.")

main()
