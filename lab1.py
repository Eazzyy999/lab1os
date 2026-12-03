import random
import threading
import time


class BankAccount:
    def __init__(self, initial_balance: float, use_lock: bool = False):
        self.balance = initial_balance
        self.expected_balance = initial_balance
        self.use_lock = use_lock
        self.lock = threading.Lock()
        self.log = []
        self.anomalies = []

    def _process_transaction(self, client_id: int, op_type: str, amount: float):
        delay = 0.0001

        if op_type == "deposit":
            current = self.balance
            time.sleep(delay)
            new_balance = current + amount
            self.balance = new_balance

            self.expected_balance += amount
            self.log.append(
                f"[Клієнт {client_id}] Поповнення: +{amount:.2f} | Баланс: {new_balance:.2f}"
            )

        elif op_type == "withdraw":
            current = self.balance
            if current >= amount:
                time.sleep(delay)
                new_balance = current - amount
                self.balance = new_balance

                self.expected_balance -= amount
                self.log.append(
                    f"[Клієнт {client_id}] Зняття: -{amount:.2f} | Баланс: {new_balance:.2f}"
                )

                if new_balance < 0:
                    self.anomalies.append(
                        f"АНОМАЛІЯ: Клієнт {client_id} зняв {amount:.2f}, баланс став {new_balance:.2f}"
                    )
            else:
                self.log.append(
                    f"[Клієнт {client_id}] Відмова у знятті -{amount:.2f} (Недостатньо коштів: {current:.2f})"
                )

    def execute(self, client_id: int, op_type: str, amount: float):
        if self.use_lock:
            with self.lock:
                self._process_transaction(client_id, op_type, amount)
        else:
            self._process_transaction(client_id, op_type, amount)


def client_worker(account: BankAccount, client_id: int, transactions_count: int):
    for _ in range(transactions_count):
        op_type = random.choice(["deposit", "withdraw"])
        amount = random.randint(10, 100)
        account.execute(client_id, op_type, amount)


def run_simulation(
    initial_balance: float,
    num_clients: int,
    tx_per_client: int,
    use_lock: bool,
    seed: int = 42,
):
    random.seed(seed)
    account = BankAccount(initial_balance, use_lock=use_lock)
    threads = []

    start_time = time.perf_counter()

    for i in range(1, num_clients + 1):
        t = threading.Thread(
            target=client_worker, args=(account, i, tx_per_client)
        )
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    elapsed_time = time.perf_counter() - start_time

    return {
        "actual_balance": account.balance,
        "expected_balance": account.expected_balance,
        "diff": account.balance - account.expected_balance,
        "anomalies_count": len(account.anomalies),
        "sample_anomalies": account.anomalies[:3],
        "sample_logs": account.log[:6],
        "time": elapsed_time,
    }


def main():
    INITIAL_BALANCE = 1000.0
    NUM_CLIENTS = 10
    TX_PER_CLIENT = 50

    print("Пункт 1-3: симуляція без синхронізації")
    res_unsafe = run_simulation(
        INITIAL_BALANCE, NUM_CLIENTS, TX_PER_CLIENT, use_lock=False
    )

    print("Приклад журналу транзакцій:")
    for entry in res_unsafe["sample_logs"]:
        print("  ", entry)

    print(
        f"\nМатематично очікуваний баланс: {res_unsafe['expected_balance']:.2f}"
    )
    print(f"Фактичний кінцевий баланс:     {res_unsafe['actual_balance']:.2f}")
    print(f"Розбіжність (похибка):         {res_unsafe['diff']:.2f}")
    print(f"Зафіксовано овердрафтів:       {res_unsafe['anomalies_count']}")
    for anomaly in res_unsafe["sample_anomalies"]:
        print("  !", anomaly)
    print(f"Час виконання:                 {res_unsafe['time']:.4f} сек\n")

    print("СИМУЛЯЦІЯ ІЗ threading.Lock")
    res_safe = run_simulation(
        INITIAL_BALANCE, NUM_CLIENTS, TX_PER_CLIENT, use_lock=True
    )

    print(
        f"Математично очікуваний баланс: {res_safe['expected_balance']:.2f}"
    )
    print(f"Фактичний кінцевий баланс:     {res_safe['actual_balance']:.2f}")
    print(f"Розбіжність (похибка):         {res_safe['diff']:.2f}")
    print(f"Зафіксовано овердрафтів:       {res_safe['anomalies_count']}")
    print(f"Час виконання:                 {res_safe['time']:.4f} сек\n")

    print("ПУНКТ 5: Дослідження масштабування та часу виконання")
    configs = [
        (2, 50),
        (5, 100),
        (10, 100),
        (20, 100),
    ]

    header = f"{'Потоки':<8} | {'Транз./потік':<13} | {'Помилка (без Lock)':<19} | {'Час без Lock (с)':<17} | {'Помилка (з Lock)':<17} | {'Час з Lock (с)':<15}"
    print(header)
    print("-" * len(header))

    for clients, tx in configs:
        u = run_simulation(INITIAL_BALANCE, clients, tx, use_lock=False)
        s = run_simulation(INITIAL_BALANCE, clients, tx, use_lock=True)
        print(
            f"{clients:<8} | {tx:<13} | {u['diff']:<19.2f} | {u['time']:<17.4f} | {s['diff']:<17.2f} | {s['time']:<15.4f}"
        )


if __name__ == "__main__":
    main()