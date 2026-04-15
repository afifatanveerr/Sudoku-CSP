import copy
from collections import deque

class SudokuCSP:
    def __init__(self, board):
        self.board = board
        self.domains = {}
        self.variables = [(r, c) for r in range(9) for c in range(9)]
        self.backtrack_calls = 0
        self.backtrack_failures = 0

        #initializing domains
        for r, c in self.variables:
            if self.board[r][c] == 0:
                self.domains[(r, c)] = set(range(1, 10))
            else:
                self.domains[(r, c)] = {self.board[r][c]}

    def neighbors(self, var):
        r, c = var
        neigh = set()
        #row and column
        for i in range(9):
            if i != c: neigh.add((r, i))
            if i != r: neigh.add((i, c))
        #3x3 box
        br, bc = 3 * (r // 3), 3 * (c // 3)
        for i in range(br, br + 3):
            for j in range(bc, bc + 3):
                if (i, j) != (r, c):
                    neigh.add((i, j))
        return neigh

    def ac3(self):
        queue = deque([(xi, xj) for xi in self.variables for xj in self.neighbors(xi)])
        while queue:
            xi, xj = queue.popleft()
            if self.revise(xi, xj):
                if not self.domains[xi]:
                    return False
                for xk in self.neighbors(xi):
                    queue.append((xk, xi))
        return True

    def revise(self, xi, xj):
        revised = False
        to_remove = set()
        for val in self.domains[xi]:
            # Remove val if no consistent value exists in neighbor
            if all(val == v for v in self.domains[xj]):
                to_remove.add(val)
        if to_remove:
            self.domains[xi] -= to_remove
            revised = True
        return revised

    def is_consistent(self, var, value):
        for neigh in self.neighbors(var):
            if len(self.domains[neigh]) == 1 and value in self.domains[neigh]:
                return False
        return True

    def select_unassigned_var(self):
        #minimum remaining values (MRV)
        unassigned = [v for v in self.variables if len(self.domains[v]) > 1]
        return min(unassigned, key=lambda v: len(self.domains[v])) if unassigned else None

    def backtrack(self):
        self.backtrack_calls += 1
        var = self.select_unassigned_var()
        if not var:
            return True  #solved

        domain_copy = copy.deepcopy(self.domains)
        for value in sorted(self.domains[var]):
            if self.is_consistent(var, value):
                self.domains[var] = {value}
                if self.ac3():
                    result = self.backtrack()
                    if result:
                        return True
            self.domains = copy.deepcopy(domain_copy)

        self.backtrack_failures += 1
        return False

    def solve(self):
        self.ac3()
        if self.backtrack():
            for r, c in self.variables:
                self.board[r][c] = list(self.domains[(r, c)])[0]
            return self.board
        else:
            return None


def read_board(filename):
    with open(filename) as f:
        lines = f.read().splitlines()
    return [[int(ch) for ch in line] for line in lines]

def print_board(board):
    for row in board:
        print(" ".join(str(x) for x in row))

if __name__ == "__main__":
    files = ["easy.txt", "medium.txt", "hard.txt", "veryhard.txt"]
    for f in files:
        board = read_board(f)
        solver = SudokuCSP(board)
        solution = solver.solve()
        print(f"\nSolution for {f}:")
        if solution:
            print_board(solution)
            print(f"Backtrack calls: {solver.backtrack_calls}")
            print(f"Backtrack failures: {solver.backtrack_failures}")
        else:
            print("No solution found for", f)
