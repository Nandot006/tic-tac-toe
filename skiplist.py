import random

class Node:
    def __init__(self, score, username, level):
        self.key = score       # score
        self.value = username  # username
        self.forward = [None] * (level + 1)


class SkipList:
    MAX_LEVEL = 6
    P = 0.5

    def __init__(self):
        self.header = Node(float('-inf'), None, self.MAX_LEVEL)
        self.level = 0

    def random_level(self):
        lvl = 0
        while random.random() < self.P and lvl < self.MAX_LEVEL:
            lvl += 1
        return lvl

    # ✅ Insert or Update Player Score Automatically
    def insert(self, score, username):
        # 1️⃣ Remove old node if it exists
        current = self.header.forward[0]
        while current:
            if current.value == username:
                self.delete(current.key)
                break
            current = current.forward[0]

        # 2️⃣ Standard skiplist insert
        update = [None] * (self.MAX_LEVEL + 1)
        current = self.header

        for i in range(self.level, -1, -1):
            while current.forward[i] and current.forward[i].key < score:
                current = current.forward[i]
            update[i] = current

        lvl = self.random_level()
        if lvl > self.level:
            for i in range(self.level + 1, lvl + 1):
                update[i] = self.header
            self.level = lvl

        new_node = Node(score, username, lvl)
        for i in range(lvl + 1):
            new_node.forward[i] = update[i].forward[i]
            update[i].forward[i] = new_node

    # ✅ Delete user by score
    def delete(self, score):
        update = [None] * (self.MAX_LEVEL + 1)
        current = self.header

        for i in range(self.level, -1, -1):
            while current.forward[i] and current.forward[i].key < score:
                current = current.forward[i]
            update[i] = current

        current = current.forward[0]
        if current and current.key == score:
            for i in range(self.level + 1):
                if update[i].forward[i] == current:
                    update[i].forward[i] = current.forward[i]

            while self.level > 0 and self.header.forward[self.level] is None:
                self.level -= 1

    # ✅ Return leaderboard as list (sorted by score DESC)
    def to_list(self):
        result = []
        current = self.header.forward[0]
        while current:
            result.append((current.value, current.key))  # (username, score)
            current = current.forward[0]
        return list(reversed(result))  # descending order

    # ✅ Display leaderboard in console
    def display_leaderboard(self):
        players = self.to_list()
        print("\n===== 🏆 Leaderboard 🏆 =====")
        print("{:<15} {:<10}".format("Player", "Score"))
        print("-" * 27)
        for name, score in players:
            print(f"{name:<15} {score:<10}")
        print("=============================\n")
