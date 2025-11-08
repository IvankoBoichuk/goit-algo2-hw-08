# Завдання 2. Реалізація Rate Limiter з використанням алгоритму Sliding Window для обмеження частоти повідомлень у чаті
# У чат-системі необхідно реалізувати механізм обмеження частоти повідомлень від користувачів для запобігання спаму. Реалізація повинна використовувати алгоритм Sliding Window для точного контролю часових інтервалів, який дозволяє відстежувати кількість повідомлень у заданому часовому вікні й обмежувати користувачів у надсиланні повідомлень, якщо ліміт перевищено.

import random
from typing import Dict
import time
from collections import deque

class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        """
        Ініціалізація Rate Limiter з алгоритмом Sliding Window.
        
        Параметри:
        -----------
        window_size : int
            Розмір часового вікна в секундах (за замовчуванням 10).
        max_requests : int
            Максимальна кількість повідомлень у вікні (за замовчуванням 1).
        """
        self.window_size = window_size
        self.max_requests = max_requests
        # Словник для зберігання історії повідомлень для кожного користувача
        self.user_messages: Dict[str, deque] = {}
    
    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        """
        Очищення застарілих запитів з вікна та оновлення активного часового вікна.
        
        Параметри:
        -----------
        user_id : str
            Ідентифікатор користувача.
        current_time : float
            Поточний час у секундах.
        """
        if user_id not in self.user_messages:
            return
        
        # Видаляємо всі повідомлення, які вийшли за межі часового вікна
        window_start = current_time - self.window_size
        messages = self.user_messages[user_id]
        
        while messages and messages[0] <= window_start:
            messages.popleft()
        
        # Якщо всі повідомлення видалені, видаляємо запис про користувача
        if not messages:
            del self.user_messages[user_id]

    def can_send_message(self, user_id: str) -> bool:
        """
        Перевірка можливості відправлення повідомлення в поточному часовому вікні.
        
        Параметри:
        -----------
        user_id : str
            Ідентифікатор користувача.
            
        Повертає:
        ----------
        bool
            True, якщо користувач може відправити повідомлення, інакше False.
        """
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        
        # Якщо користувача немає в словнику або кількість повідомлень менша за ліміт
        if user_id not in self.user_messages:
            return True
        
        return len(self.user_messages[user_id]) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        """
        Запис нового повідомлення й оновлення історії користувача.
        
        Параметри:
        -----------
        user_id : str
            Ідентифікатор користувача.
            
        Повертає:
        ----------
        bool
            True, якщо повідомлення записано успішно, інакше False.
        """
        if not self.can_send_message(user_id):
            return False
        
        current_time = time.time()
        
        # Якщо користувача немає в словнику, створюємо нову чергу
        if user_id not in self.user_messages:
            self.user_messages[user_id] = deque()
        
        # Додаємо час повідомлення до черги
        self.user_messages[user_id].append(current_time)
        return True

    def time_until_next_allowed(self, user_id: str) -> float:
        """
        Розрахунок часу очікування до можливості відправлення наступного повідомлення.
        
        Параметри:
        -----------
        user_id : str
            Ідентифікатор користувача.
            
        Повертає:
        ----------
        float
            Час очікування в секундах. 0, якщо користувач може відправити повідомлення зараз.
        """
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        
        # Якщо користувач може відправити повідомлення зараз
        if self.can_send_message(user_id):
            return 0.0
        
        # Якщо користувач має повідомлення, розраховуємо час очікування
        if user_id in self.user_messages and self.user_messages[user_id]:
            oldest_message = self.user_messages[user_id][0]
            time_to_wait = (oldest_message + self.window_size) - current_time
            return max(0.0, time_to_wait)
        
        return 0.0


# Демонстрація роботи
def test_rate_limiter():
    # Створюємо rate limiter: вікно 10 секунд, 1 повідомлення
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    # Симулюємо потік повідомлень від користувачів (послідовні ID від 1 до 20)
    print("\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11):
        # Симулюємо різних користувачів (ID від 1 до 5)
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")

        # Невелика затримка між повідомленнями для реалістичності
        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

    # Чекаємо, поки вікно очиститься
    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")
        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

if __name__ == "__main__":
    test_rate_limiter()
