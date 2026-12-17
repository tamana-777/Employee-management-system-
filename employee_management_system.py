import sqlite3

DB_FILE = "employee_records.db"


def connect_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            emp_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            dept TEXT NOT NULL,
            role TEXT NOT NULL,
            salary REAL DEFAULT 0.0,
            phone TEXT
        )
    """)
    conn.commit()
    return conn


def get_tax_and_net_salary(salary):
    # Simple annual/monthly slab estimation for project logic
    if salary >= 80000:
        tax = salary * 0.10
    elif salary >= 50000:
        tax = salary * 0.05
    else:
        tax = 0.0
    return tax, salary - tax


def add_employee(conn):
    print("\n--- Add New Employee ---")
    emp_id = input("Employee ID (e.g. EMP01): ").strip().upper()
    name = input("Employee Name: ").strip()
    dept = input("Department (e.g. IT, HR, Sales): ").strip().upper()
    role = input("Designation / Role: ").strip()

    if not emp_id or not name or not dept or not role:
        print("Employee ID, Name, Department, and Role are required.")
        return

    try:
        salary = float(input("Monthly Salary (or press Enter for 0): ").strip() or "0")
    except ValueError:
        print("Invalid salary input. Setting salary to 0.")
        salary = 0.0

    phone = input("Phone Number (optional): ").strip()

    try:
        conn.execute(
            "INSERT INTO employees (emp_id, name, dept, role, salary, phone) VALUES (?, ?, ?, ?, ?, ?)",
            (emp_id, name, dept, role, salary, phone),
        )
        conn.commit()
        print("Employee added successfully.")
    except sqlite3.IntegrityError:
        print("An employee with this ID already exists.")


def view_employees(conn):
    print("\n--- All Employees ---")
    rows = conn.execute(
        "SELECT emp_id, name, dept, role, salary, phone FROM employees ORDER BY emp_id"
    ).fetchall()

    if not rows:
        print("No records found.")
        return

    print(f"{'ID':<8} {'Name':<18} {'Dept':<8} {'Role':<15} {'Salary':<10} {'Net Pay':<10} {'Phone':<14}")
    print("-" * 86)
    for emp_id, name, dept, role, salary, phone in rows:
        _, net_pay = get_tax_and_net_salary(salary)
        print(f"{emp_id:<8} {name:<18} {dept:<8} {role:<15} {salary:<10.1f} {net_pay:<10.1f} {phone or '-':<14}")


def search_employee(conn):
    print("\n--- Search Employee ---")
    key = input("Enter Employee ID or part of Name: ").strip()
    if not key:
        print("Please enter something to search.")
        return

    rows = conn.execute(
        "SELECT emp_id, name, dept, role, salary, phone FROM employees WHERE emp_id = ? OR name LIKE ?",
        (key.upper(), f"%{key}%"),
    ).fetchall()

    if not rows:
        print("No matching employee found.")
        return

    for emp_id, name, dept, role, salary, phone in rows:
        tax, net_pay = get_tax_and_net_salary(salary)
        print(
            f"ID: {emp_id} | Name: {name} | Dept: {dept} | Role: {role} | "
            f"Salary: {salary:.2f} | Tax: {tax:.2f} | Net: {net_pay:.2f} | Phone: {phone or 'N/A'}"
        )


def update_employee(conn):
    print("\n--- Update Role / Salary ---")
    emp_id = input("Enter Employee ID to update: ").strip().upper()
    cur = conn.execute("SELECT name, role, salary FROM employees WHERE emp_id = ?", (emp_id,)).fetchone()

    if not cur:
        print("Employee not found.")
        return

    name, old_role, old_salary = cur
    print(f"Updating {name} (Current Role: {old_role}, Salary: {old_salary})")

    new_role = input(f"New Role [{old_role}]: ").strip() or old_role
    salary_input = input(f"New Monthly Salary [{old_salary}]: ").strip()

    if salary_input:
        try:
            new_salary = float(salary_input)
        except ValueError:
            print("Invalid number. Keeping old salary.")
            new_salary = old_salary
    else:
        new_salary = old_salary

    conn.execute(
        "UPDATE employees SET role = ?, salary = ? WHERE emp_id = ?",
        (new_role, new_salary, emp_id),
    )
    conn.commit()
    print("Employee record updated.")


def delete_employee(conn):
    print("\n--- Delete Employee ---")
    emp_id = input("Enter Employee ID to delete: ").strip().upper()
    cur = conn.execute("SELECT name FROM employees WHERE emp_id = ?", (emp_id,)).fetchone()

    if not cur:
        print("Employee not found.")
        return

    confirm = input(f"Delete '{cur[0]}' (ID: {emp_id})? (y/n): ").strip().lower()
    if confirm == "y":
        conn.execute("DELETE FROM employees WHERE emp_id = ?", (emp_id,))
        conn.commit()
        print("Employee deleted.")
    else:
        print("Cancelled.")


def dept_summary(conn):
    print("\n--- Department Salary Summary ---")
    rows = conn.execute(
        "SELECT dept, COUNT(*), SUM(salary), AVG(salary) FROM employees GROUP BY dept ORDER BY dept"
    ).fetchall()

    if not rows:
        print("No data available for summary.")
        return

    for dept, count, total_sal, avg_sal in rows:
        total_val = total_sal if total_sal is not None else 0.0
        avg_val = avg_sal if avg_sal is not None else 0.0
        print(f"{dept:<10} -> Staff: {count:<4} | Total Payroll: {total_val:<10.2f} | Avg Salary: {avg_val:.2f}")


def main():
    conn = connect_db()
    try:
        while True:
            print("\n==============================")
            print("  Employee Management System")
            print("==============================")
            print("1. Add Employee")
            print("2. View All Employees")
            print("3. Search Employee")
            print("4. Update Role / Salary")
            print("5. Delete Employee")
            print("6. Department Salary Summary")
            print("0. Exit")

            choice = input("Choose an option: ").strip()

            if choice == "1":
                add_employee(conn)
            elif choice == "2":
                view_employees(conn)
            elif choice == "3":
                search_employee(conn)
            elif choice == "4":
                update_employee(conn)
            elif choice == "5":
                delete_employee(conn)
            elif choice == "6":
                dept_summary(conn)
            elif choice == "0":
                print("Exiting program. Bye!")
                break
            else:
                print("Invalid choice. Try again.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
