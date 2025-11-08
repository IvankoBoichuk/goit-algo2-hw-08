# Завдання 1. Оптимізація доступу до даних за допомогою LRU-кешу

# Реалізуйте програму, що демонструє, як LRU-кеш пришвидшує багаторазові «гарячі» запити до великого масиву чисел.

import random

class Node:
    def __init__(self, key, value):
        self.data = (key, value)
        self.next = None
        self.prev = None

class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None

    def push(self, key, value):
        new_node = Node(key, value)
        new_node.next = self.head
        if self.head:
            self.head.prev = new_node
        else:
            self.tail = new_node
        self.head = new_node
        return new_node

    def remove(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = None
        node.next = None

    def move_to_front(self, node):
        if node != self.head:
            self.remove(node)
            node.next = self.head
            self.head.prev = node
            self.head = node

    def remove_last(self):
        if self.tail:
            last = self.tail
            self.remove(last)
            return last
        return None

class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = {}
        self.list = DoublyLinkedList()

    def get(self, key):
        if key in self.cache:
            node = self.cache[key]
            self.list.move_to_front(node)
            return node.data[1]
        return -1

    def put(self, key, value):
        if key in self.cache:
            node = self.cache[key]
            node.data = (key, value)
            self.list.move_to_front(node)
        else:
            if len(self.cache) >= self.capacity:
                last = self.list.remove_last()
                if last:
                    del self.cache[last.data[0]]
            new_node = self.list.push(key, value)
            self.cache[key] = new_node

def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    """Генерує список запитів до масиву розміру n.
    
    Параметри:
    -----------
    n : int
        Розмір масиву, для цього завдання використовуйте n = 100_000.
    
    q : int
        Кількість запитів у тесті, для цього завдання використовуйте q = 50_000.
    
    hot_pool : int, optional
        Кількість «гарячих» (часто використовуваних) діапазонів, тобто тих відрізків,
        до яких запити будуть надходити найчастіше. За замовчуванням 30.
    
    p_hot : float, optional
        Ймовірність, що новий запит типу Range буде взято саме з цього «гарячого» пулу.
        У нашій моделі це 95 %, тобто практично всі Range-запити дублюють популярні діапазони.
        За замовчуванням 0.95.
    
    p_update : float, optional
        Частка запитів, які є оновленням значення елемента. У нашому прикладі 3 %
        (решта 97 % — це запити на суму). За замовчуванням 0.03.
    
    Повертає:
    ----------
    list
        Список кортежів з запитами: ("Update", idx, val) або ("Range", left, right).
    """
    
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries

def range_sum_no_cache(array, left, right):
    """Повертає суму елементів масиву від left до right включно без кешування."""
    return sum(array[left:right+1])

def update_no_cache(array, index, value):
    """Оновлює елемент масиву без кешування."""
    array[index] = value

def range_sum_with_cache(array, left, right):
    """Виконує пошук у готовому класі LRUCache (ємність K = 1000).
    Якщо cache.get() повертає −1 (cache-miss), обчислює суму,
    зберігає її методом put() і повертає результат."""
    key = (left, right)
    result = cache.get(key)
    if result == -1:  # cache miss
        result = sum(array[left:right+1])
        cache.put(key, result)
    return result

def update_with_cache(array, index, value):
    """Оновлює масив і видаляє всі діапазони з кешу, що містять змінений index.
    Інвалідація здійснюється лінійним проходом по ключах кешу."""
    array[index] = value
    # Інвалідація кешу: видаляємо всі діапазони, що містять змінений індекс
    keys_to_remove = []
    for key in cache.cache.keys():
        left, right = key
        if left <= index <= right:
            keys_to_remove.append(key)
    
    for key in keys_to_remove:
        node = cache.cache[key]
        cache.list.remove(node)
        del cache.cache[key]

if __name__ == "__main__":
    import time
    
    # Параметри тестування
    n = 100_000
    q = 50_000
    
    # Ініціалізація масиву
    array = [random.randint(1, 100) for _ in range(n)]
    
    # Генерація запитів
    queries = make_queries(n, q)
    
    # Тест без кешу
    array_no_cache = array.copy()
    start_time = time.time()
    for query in queries:
        if query[0] == "Range":
            _, left, right = query
            range_sum_no_cache(array_no_cache, left, right)
        else:  # Update
            _, index, value = query
            update_no_cache(array_no_cache, index, value)
    time_no_cache = time.time() - start_time
    
    # Тест з LRU-кешем
    array_with_cache = array.copy()
    cache = LRUCache(1000)  # Скидання кешу
    start_time = time.time()
    for query in queries:
        if query[0] == "Range":
            _, left, right = query
            range_sum_with_cache(array_with_cache, left, right)
        else:  # Update
            _, index, value = query
            update_with_cache(array_with_cache, index, value)
    time_with_cache = time.time() - start_time
    
    # Виведення результатів
    speedup = time_no_cache / time_with_cache
    print(f"Без кешу : {time_no_cache:6.2f} c")
    print(f"LRU-кеш  : {time_with_cache:6.2f} c  (прискорення ×{speedup:.1f})")
