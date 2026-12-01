"""Centralized SQL Server (T-SQL) queries for all tables and dashboard views.

Keeping all Data Manipulation / Query (DML / DQL) statements in this module
separates SQL logic from the Tkinter GUI (`main.py`, `ui_common.py`) and from
the database schema definition (`sql/create_database.sql` - DDL).
"""

# ============================================================================
# 1. CUSTOMER TABLE QUERIES
# ============================================================================

# Fetch all customers ordered alphabetically for the Customers table.
CUSTOMERS_LIST_QUERY = """
    SELECT CUSTOMER_ID, NAME, PHONE, ADDRESS
    FROM CUSTOMER
    ORDER BY NAME
"""

# Count dependent records before cascade-deleting a customer.
CUSTOMER_DEVICE_COUNT_QUERY = (
    "SELECT COUNT(*) AS cnt FROM DEVICE WHERE CUSTOMER_ID = ?"
)
CUSTOMER_REPAIR_COUNT_QUERY = """
    SELECT COUNT(*) AS cnt
    FROM REPAIRS AS r
    JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
    WHERE d.CUSTOMER_ID = ?
"""
CUSTOMER_PAYMENT_COUNT_QUERY = """
    SELECT COUNT(*) AS cnt
    FROM PAYMENT AS p
    JOIN REPAIRS AS r ON r.REPAIR_ID = p.REPAIR_ID
    JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
    WHERE d.CUSTOMER_ID = ?
"""
CUSTOMER_REPAIR_MODULE_COUNT_QUERY = """
    SELECT COUNT(*) AS cnt
    FROM REPAIR_MODULE AS rm
    JOIN REPAIRS AS r ON r.REPAIR_ID = rm.REPAIR_ID
    JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
    WHERE d.CUSTOMER_ID = ?
"""


# ============================================================================
# 2. DEVICE TABLE QUERIES
# ============================================================================

# Fetch all devices joined with their owner's name for the Devices table.
DEVICES_LIST_QUERY = """
    SELECT d.DEVICE_ID, c.NAME AS CUSTOMER_NAME, d.CATEGORY, d.BRAND, d.MODEL_NUM
    FROM DEVICE AS d
    JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
    ORDER BY c.NAME, d.BRAND, d.MODEL_NUM
"""

# Dropdown options: list all customers (value=CUSTOMER_ID, label="Name · Phone").
DEVICE_CUSTOMER_OPTIONS_QUERY = """
    SELECT CUSTOMER_ID AS value,
           CONCAT(NAME, '  ·  ', PHONE) AS label
    FROM CUSTOMER
    ORDER BY NAME
"""

# Count dependent records before cascade-deleting a device.
DEVICE_REPAIR_COUNT_QUERY = (
    "SELECT COUNT(*) AS cnt FROM REPAIRS WHERE DEVICE_ID = ?"
)
DEVICE_PAYMENT_COUNT_QUERY = """
    SELECT COUNT(*) AS cnt
    FROM PAYMENT AS p
    JOIN REPAIRS AS r ON r.REPAIR_ID = p.REPAIR_ID
    WHERE r.DEVICE_ID = ?
"""
DEVICE_REPAIR_MODULE_COUNT_QUERY = """
    SELECT COUNT(*) AS cnt
    FROM REPAIR_MODULE AS rm
    JOIN REPAIRS AS r ON r.REPAIR_ID = rm.REPAIR_ID
    WHERE r.DEVICE_ID = ?
"""


# ============================================================================
# 3. REPAIR_SHOP TABLE QUERIES
# ============================================================================

# Fetch all repair shops ordered by name.
REPAIR_SHOPS_LIST_QUERY = """
    SELECT REPAIR_SHOP_ID, NAME, STAFF_COUNT, EMAIL, LOCATION
    FROM REPAIR_SHOP
    ORDER BY NAME
"""

# Count dependent records before cascade-deleting a repair shop.
REPAIR_SHOP_REPAIR_COUNT_QUERY = (
    "SELECT COUNT(*) AS cnt FROM REPAIRS WHERE REPAIR_SHOP_ID = ?"
)
REPAIR_SHOP_PAYMENT_COUNT_QUERY = """
    SELECT COUNT(*) AS cnt
    FROM PAYMENT AS p
    JOIN REPAIRS AS r ON r.REPAIR_ID = p.REPAIR_ID
    WHERE r.REPAIR_SHOP_ID = ?
"""
REPAIR_SHOP_REPAIR_MODULE_COUNT_QUERY = """
    SELECT COUNT(*) AS cnt
    FROM REPAIR_MODULE AS rm
    JOIN REPAIRS AS r ON r.REPAIR_ID = rm.REPAIR_ID
    WHERE r.REPAIR_SHOP_ID = ?
"""


# ============================================================================
# 4. MODULE_SUPPLIERS TABLE QUERIES
# ============================================================================

# Fetch all module suppliers ordered by name.
SUPPLIERS_LIST_QUERY = """
    SELECT SUPPLIER_ID, NAME, EMAIL, PHONE, LOCATION
    FROM MODULE_SUPPLIERS
    ORDER BY NAME
"""

# Count linked modules in SUPPLIER_MODULE before deleting a supplier.
SUPPLIER_MODULE_COUNT_QUERY = """
    SELECT COUNT(*) AS cnt
    FROM SUPPLIER_MODULE
    WHERE SUPPLIER_ID = ?
"""


# ============================================================================
# 5. MODULE TABLE QUERIES
# ============================================================================

# Fetch all spare-part modules ordered by name and module number.
MODULES_LIST_QUERY = """
    SELECT MODULE_ID, MANUFACTURER, MODULE_NUMBER, NAME, CATEGORY, QUANTITY
    FROM MODULE
    ORDER BY NAME, MODULE_NUMBER
"""

# Count supplier and repair associations before deleting a module.
MODULE_SUPPLIER_COUNT_QUERY = (
    "SELECT COUNT(*) AS cnt FROM SUPPLIER_MODULE WHERE MODULE_ID = ?"
)
MODULE_REPAIR_COUNT_QUERY = (
    "SELECT COUNT(*) AS cnt FROM REPAIR_MODULE WHERE MODULE_ID = ?"
)


# ============================================================================
# 6. REPAIRS TABLE QUERIES
# ============================================================================

# Fetch all repairs with customer, device, shop, and computed remaining balance.
# Remaining balance = REPAIR_COST - SUM(Paid PAYMENT.AMOUNT), clamped at >= 0.
REPAIRS_LIST_QUERY = """
    SELECT r.REPAIR_ID,
           c.NAME AS CUSTOMER_NAME,
           CONCAT(d.BRAND, ' ', d.MODEL_NUM) AS DEVICE_NAME,
           s.NAME AS SHOP_NAME,
           r.DATE_IN, r.DATE_OUT, r.STATUS, r.REPAIR_COST,
           CASE
               WHEN r.REPAIR_COST - COALESCE(p.PAID_TOTAL, 0) < 0 THEN 0
               ELSE r.REPAIR_COST - COALESCE(p.PAID_TOTAL, 0)
           END AS REMAINING
    FROM REPAIRS AS r
    JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
    JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
    JOIN REPAIR_SHOP AS s ON s.REPAIR_SHOP_ID = r.REPAIR_SHOP_ID
    LEFT JOIN (
        SELECT REPAIR_ID, SUM(AMOUNT) AS PAID_TOTAL
        FROM PAYMENT
        WHERE STATUS = 'Paid'
        GROUP BY REPAIR_ID
    ) AS p ON p.REPAIR_ID = r.REPAIR_ID
    ORDER BY r.DATE_IN DESC, c.NAME
"""

# Dropdown options: list devices with owner name and short ID.
REPAIR_DEVICE_OPTIONS_QUERY = """
    SELECT d.DEVICE_ID AS value,
           CONCAT(c.NAME, '  ·  ', d.BRAND, ' ', d.MODEL_NUM,
                  '  (', LEFT(d.DEVICE_ID, 8), ')') AS label
    FROM DEVICE AS d
    JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
    ORDER BY c.NAME, d.BRAND, d.MODEL_NUM
"""

# Dropdown options: list repair shops with location and short ID.
REPAIR_SHOP_OPTIONS_QUERY = """
    SELECT REPAIR_SHOP_ID AS value,
           CONCAT(NAME, '  ·  ', LOCATION,
                  '  (', LEFT(REPAIR_SHOP_ID, 8), ')') AS label
    FROM REPAIR_SHOP
    ORDER BY NAME
"""

# Count dependent payments and module links before deleting a repair.
REPAIR_PAYMENT_COUNT_QUERY = (
    "SELECT COUNT(*) AS cnt FROM PAYMENT WHERE REPAIR_ID = ?"
)
REPAIR_MODULE_COUNT_QUERY = (
    "SELECT COUNT(*) AS cnt FROM REPAIR_MODULE WHERE REPAIR_ID = ?"
)


# ============================================================================
# 7. PAYMENT TABLE QUERIES
# ============================================================================

# Fetch all payments joined with repair, device, and customer details.
PAYMENTS_LIST_QUERY = """
    SELECT p.PAYMENT_ID,
           c.NAME AS CUSTOMER_NAME,
           CONCAT(d.BRAND, ' ', d.MODEL_NUM) AS DEVICE_NAME,
           p.AMOUNT, p.PAYMENT_TYPE, p.STATUS, p.PAYMENT_DATE
    FROM PAYMENT AS p
    JOIN REPAIRS AS r ON r.REPAIR_ID = p.REPAIR_ID
    JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
    JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
    ORDER BY p.PAYMENT_DATE DESC, c.NAME
"""

# Dropdown options: list repairs for the Payment form.
PAYMENT_REPAIR_OPTIONS_QUERY = """
    SELECT r.REPAIR_ID AS value,
           CONCAT(c.NAME, '  ·  ', d.BRAND, ' ', d.MODEL_NUM,
                  '  ·  ', CONVERT(varchar(10), r.DATE_IN, 23),
                  '  (', LEFT(r.REPAIR_ID, 8), ')') AS label
    FROM REPAIRS AS r
    JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
    JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
    ORDER BY r.DATE_IN DESC, c.NAME
"""

# Calculate total repair cost and prior Paid total for a given repair
# (excluding the current PAYMENT_ID when editing an existing payment).
REPAIR_PAYMENT_SUMMARY_QUERY = """
    SELECT r.REPAIR_COST,
           COALESCE((
               SELECT SUM(p.AMOUNT)
               FROM PAYMENT AS p
               WHERE p.REPAIR_ID = r.REPAIR_ID
                 AND p.STATUS = 'Paid'
                 AND (? IS NULL OR p.PAYMENT_ID <> ?)
           ), 0) AS PAID_TOTAL
    FROM REPAIRS AS r
    WHERE r.REPAIR_ID = ?
"""


# ============================================================================
# 8. DASHBOARD ANALYTICS QUERIES (main.py)
# ============================================================================

# Top 4 KPI card metrics in a single query.
DASHBOARD_STATS_QUERY = """
    SELECT
        (SELECT COUNT(*) FROM CUSTOMER) AS CUSTOMERS,
        (SELECT COUNT(*) FROM DEVICE) AS DEVICES,
        (SELECT COUNT(*) FROM REPAIRS
         WHERE STATUS NOT IN ('Completed', 'Cancelled')) AS ACTIVE_REPAIRS,
        (SELECT COALESCE(SUM(AMOUNT), 0) FROM PAYMENT
         WHERE STATUS = 'Paid') AS REVENUE
"""

# Group repairs by status for the Repair Pipeline chart.
PIPELINE_QUERY = """
    SELECT STATUS, COUNT(*) AS CNT
    FROM REPAIRS
    GROUP BY STATUS
"""

# Fetch the 5 most recent repairs for the Dashboard Activity card.
RECENT_REPAIRS_QUERY = """
    SELECT TOP 5
           r.REPAIR_ID,
           c.NAME AS CUSTOMER_NAME,
           CONCAT(d.BRAND, ' ', d.MODEL_NUM) AS DEVICE_NAME,
           s.NAME AS SHOP_NAME,
           r.STATUS,
           r.DATE_IN
    FROM REPAIRS AS r
    JOIN DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID
    JOIN CUSTOMER AS c ON c.CUSTOMER_ID = d.CUSTOMER_ID
    JOIN REPAIR_SHOP AS s ON s.REPAIR_SHOP_ID = r.REPAIR_SHOP_ID
    ORDER BY r.DATE_IN DESC, r.REPAIR_ID DESC
"""

# Fetch customers who still have an unpaid remaining balance (> 0).
CUSTOMER_BALANCES_QUERY = """
    SELECT TOP 6
           c.CUSTOMER_ID,
           c.NAME,
           c.PHONE,
           COALESCE(SUM(r.REPAIR_COST), 0) AS TOTAL_COST,
           COALESCE(SUM(p.PAID_TOTAL), 0) AS TOTAL_PAID,
           CASE
               WHEN COALESCE(SUM(r.REPAIR_COST), 0) - COALESCE(SUM(p.PAID_TOTAL), 0) < 0 THEN 0
               ELSE COALESCE(SUM(r.REPAIR_COST), 0) - COALESCE(SUM(p.PAID_TOTAL), 0)
           END AS REMAINING
    FROM CUSTOMER AS c
    JOIN DEVICE AS d ON d.CUSTOMER_ID = c.CUSTOMER_ID
    JOIN REPAIRS AS r ON r.DEVICE_ID = d.DEVICE_ID
    LEFT JOIN (
        SELECT REPAIR_ID, SUM(AMOUNT) AS PAID_TOTAL
        FROM PAYMENT
        WHERE STATUS = 'Paid'
        GROUP BY REPAIR_ID
    ) AS p ON p.REPAIR_ID = r.REPAIR_ID
    GROUP BY c.CUSTOMER_ID, c.NAME, c.PHONE
    HAVING COALESCE(SUM(r.REPAIR_COST), 0) - COALESCE(SUM(p.PAID_TOTAL), 0) > 0
    ORDER BY REMAINING DESC, c.NAME
"""


# ============================================================================
# 9. GENERIC CRUD & MANY-TO-MANY QUERY BUILDERS (ui_common.py)
# ============================================================================

def select_record_by_id_query(table, id_column, field_names):
    """Build a parameterized SELECT query to load one record for editing."""
    selected_fields = ", ".join(field_names)
    return f"SELECT {selected_fields} FROM {table} WHERE {id_column} = ?"


def insert_record_query(table, field_names):
    """Build a parameterized INSERT statement for a table."""
    names = ", ".join(field_names)
    marks = ", ".join("?" for _ in field_names)
    return f"INSERT INTO {table} ({names}) VALUES ({marks})"


def update_record_query(table, id_column, field_names):
    """Build a parameterized UPDATE statement for a table."""
    assignments = ", ".join(f"{name} = ?" for name in field_names)
    return f"UPDATE {table} SET {assignments} WHERE {id_column} = ?"


def delete_record_query(table, id_column):
    """Build a parameterized DELETE, restoring stock for cascading repair links."""
    repair_scopes = {
        "REPAIRS": ("", "r.REPAIR_ID = @record_id"),
        "DEVICE": (
            "JOIN dbo.DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID",
            "r.DEVICE_ID = @record_id",
        ),
        "CUSTOMER": (
            "JOIN dbo.DEVICE AS d ON d.DEVICE_ID = r.DEVICE_ID",
            "d.CUSTOMER_ID = @record_id",
        ),
        "REPAIR_SHOP": ("", "r.REPAIR_SHOP_ID = @record_id"),
    }
    if table not in repair_scopes:
        return f"DELETE FROM {table} WHERE {id_column} = ?"

    repair_joins, repair_filter = repair_scopes[table]
    delete_links = (
        "DELETE rm FROM dbo.REPAIR_MODULE AS rm "
        "JOIN dbo.REPAIRS AS r ON r.REPAIR_ID = rm.REPAIR_ID "
        f"{repair_joins} WHERE {repair_filter};"
    )

    return f"""
        DECLARE @record_id NVARCHAR(36) = ?;
        BEGIN TRY
            BEGIN TRANSACTION;
            UPDATE m
            SET m.QUANTITY = m.QUANTITY + inventory.QUANTITY_USED
            FROM dbo.MODULE AS m
            JOIN (
                SELECT rm.MODULE_ID, SUM(rm.QUANTITY_USED) AS QUANTITY_USED
                FROM dbo.REPAIR_MODULE AS rm
                JOIN dbo.REPAIRS AS r ON r.REPAIR_ID = rm.REPAIR_ID
                {repair_joins}
                WHERE {repair_filter}
                GROUP BY rm.MODULE_ID
            ) AS inventory ON inventory.MODULE_ID = m.MODULE_ID;
            {delete_links}
            DELETE FROM dbo.{table} WHERE {id_column} = @record_id;
            COMMIT TRANSACTION;
        END TRY
        BEGIN CATCH
            IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
            THROW;
        END CATCH;
    """


REPAIR_FORM_MODULES_QUERY = """
    SELECT m.MODULE_ID AS value,
           CONCAT(m.NAME, ' - ', m.MODULE_NUMBER,
                  ' (', LEFT(m.MODULE_ID, 8), ')') AS label,
           m.QUANTITY + COALESCE(rm.QUANTITY_USED, 0) AS available_quantity,
           rm.QUANTITY_USED AS quantity_used
    FROM MODULE AS m
    LEFT JOIN REPAIR_MODULE AS rm
        ON rm.MODULE_ID = m.MODULE_ID AND rm.REPAIR_ID = ?
    WHERE m.QUANTITY + COALESCE(rm.QUANTITY_USED, 0) > 0
       OR rm.REPAIR_ID IS NOT NULL
    ORDER BY m.NAME, m.MODULE_NUMBER
"""


def save_repair_with_modules_query(field_names, editing, module_count):
    """Build one transaction for saving a repair and reconciling its modules."""
    names = ", ".join(field_names)
    if editing:
        assignments = ", ".join(f"{name} = ?" for name in field_names)
        save_repair = (
            f"UPDATE dbo.REPAIRS SET {assignments} "
            "WHERE REPAIR_ID = @repair_id;\n"
            "IF @@ROWCOUNT = 0 "
            "THROW 50002, 'Repair no longer exists.', 1;"
        )
    else:
        value_marks = ", ".join("?" for _ in field_names)
        save_repair = (
            f"INSERT INTO dbo.REPAIRS (REPAIR_ID, {names}) "
            f"VALUES (@repair_id, {value_marks});"
        )

    module_statements = []
    for _ in range(module_count):
        module_statements.append(
            """
            UPDATE dbo.MODULE WITH (UPDLOCK)
            SET QUANTITY = QUANTITY - ?
            WHERE MODULE_ID = ? AND QUANTITY >= ?;
            IF @@ROWCOUNT = 0
                THROW 50001, 'Insufficient module stock.', 1;
            INSERT INTO dbo.REPAIR_MODULE
                (REPAIR_ID, MODULE_ID, QUANTITY_USED)
            VALUES (@repair_id, ?, ?);
            """
        )

    return f"""
        DECLARE @repair_id NVARCHAR(36) = ?;
        BEGIN TRY
            BEGIN TRANSACTION;
            {save_repair}
            UPDATE m
            SET m.QUANTITY = m.QUANTITY + rm.QUANTITY_USED
            FROM dbo.MODULE AS m
            JOIN dbo.REPAIR_MODULE AS rm ON rm.MODULE_ID = m.MODULE_ID
            WHERE rm.REPAIR_ID = @repair_id;
            DELETE FROM dbo.REPAIR_MODULE WHERE REPAIR_ID = @repair_id;
            {''.join(module_statements)}
            COMMIT TRANSACTION;
        END TRY
        BEGIN CATCH
            IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
            THROW;
        END CATCH;
    """


def available_modules_query(junction_table, entity_column):
    """Fetch modules NOT yet linked in a junction table (SUPPLIER_MODULE / REPAIR_MODULE)."""
    stock_column = ", m.QUANTITY AS stock" if junction_table == "REPAIR_MODULE" else ""
    stock_filter = "AND m.QUANTITY > 0" if junction_table == "REPAIR_MODULE" else ""
    stock_label = (
        " + ' (Stock: ' + CONVERT(varchar(12), m.QUANTITY) + ')'"
        if junction_table == "REPAIR_MODULE"
        else ""
    )
    return f"""
        SELECT m.MODULE_ID AS value{stock_column},
               CONCAT(m.NAME, ' - ', m.MODULE_NUMBER, ' (', LEFT(m.MODULE_ID, 8), ')'
                      {stock_label}) AS label
        FROM MODULE AS m
        WHERE NOT EXISTS (
            SELECT 1 FROM {junction_table} AS j
            WHERE j.{entity_column} = ?
              AND j.MODULE_ID = m.MODULE_ID
        )
        {stock_filter}
        ORDER BY m.NAME
    """


def associated_modules_query(junction_table, entity_column):
    """Fetch modules ALREADY linked in a junction table (SUPPLIER_MODULE / REPAIR_MODULE)."""
    used_column = ", j.QUANTITY_USED AS quantity_used" if junction_table == "REPAIR_MODULE" else ""
    used_label = (
        " + ' (Used: ' + CONVERT(varchar(12), j.QUANTITY_USED) + ')'"
        if junction_table == "REPAIR_MODULE"
        else ""
    )
    return f"""
        SELECT m.MODULE_ID AS value{used_column},
               CONCAT(m.NAME, ' - ', m.MODULE_NUMBER, ' (', LEFT(m.MODULE_ID, 8), ')'
                      {used_label}) AS label
        FROM MODULE AS m
        JOIN {junction_table} AS j ON j.MODULE_ID = m.MODULE_ID
        WHERE j.{entity_column} = ?
        ORDER BY m.NAME
    """


def insert_relationship_query(junction_table, entity_column):
    """Build a parameterized INSERT, deducting stock for repair-module links."""
    if junction_table == "REPAIR_MODULE":
        return f"""
            BEGIN TRY
                BEGIN TRANSACTION;
                UPDATE dbo.MODULE WITH (UPDLOCK)
                SET QUANTITY = QUANTITY - ?
                WHERE MODULE_ID = ? AND QUANTITY >= ?;
                IF @@ROWCOUNT = 0
                    THROW 50001, 'Insufficient module stock.', 1;
                INSERT INTO dbo.REPAIR_MODULE
                    ({entity_column}, MODULE_ID, QUANTITY_USED)
                VALUES (?, ?, ?);
                COMMIT TRANSACTION;
            END TRY
            BEGIN CATCH
                IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
                THROW;
            END CATCH;
        """
    return (
        f"INSERT INTO {junction_table} ({entity_column}, MODULE_ID) VALUES (?, ?)"
    )


def delete_relationship_query(junction_table, entity_column):
    """Build a parameterized DELETE, restoring stock for repair-module links."""
    if junction_table == "REPAIR_MODULE":
        return f"""
            BEGIN TRY
                BEGIN TRANSACTION;
                UPDATE m
                SET m.QUANTITY = m.QUANTITY + rm.QUANTITY_USED
                FROM dbo.MODULE AS m
                JOIN dbo.REPAIR_MODULE AS rm ON rm.MODULE_ID = m.MODULE_ID
                WHERE rm.{entity_column} = ? AND rm.MODULE_ID = ?;
                DELETE FROM dbo.REPAIR_MODULE
                WHERE {entity_column} = ? AND MODULE_ID = ?;
                COMMIT TRANSACTION;
            END TRY
            BEGIN CATCH
                IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
                THROW;
            END CATCH;
        """
    return (
        f"DELETE FROM {junction_table} "
        f"WHERE {entity_column} = ? AND MODULE_ID = ?"
    )
