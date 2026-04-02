import copy

# Define the grammar
# Augmented grammar: S' -> E
productions = {
    "S'": [["E"]],
    "E": [["E", "+", "T"], ["T"]],
    "T": [["T", "*", "F"], ["F"]],
    "F": [["(", "E", ")"], ["id"]]
}

# Terminals and non-terminals
terminals = ["+", "*", "(", ")", "id", "$"]
non_terminals = ["S'", "E", "T", "F"]

# Function to compute FIRST sets
def compute_first():
    first = {nt: set() for nt in non_terminals}
    changed = True
    while changed:
        changed = False
        for nt in non_terminals:
            for prod in productions[nt]:
                if prod[0] in terminals:
                    if prod[0] not in first[nt]:
                        first[nt].add(prod[0])
                        changed = True
                elif prod[0] in non_terminals:
                    for sym in first[prod[0]]:
                        if sym not in first[nt]:
                            first[nt].add(sym)
                            changed = True
                    if 'ε' in first[prod[0]] and len(prod) > 1:
                        # Handle epsilon, but in this grammar, no epsilon
                        pass
    return first

# Function to compute FOLLOW sets
def compute_follow(first):
    follow = {nt: set() for nt in non_terminals}
    follow["S'"].add("$")
    changed = True
    while changed:
        changed = False
        for nt in non_terminals:
            for prod in productions[nt]:
                for i in range(len(prod)):
                    if prod[i] in non_terminals:
                        # Add FIRST of the rest
                        rest = prod[i+1:]
                        if rest:
                            for sym in rest:
                                if sym in terminals:
                                    if sym not in follow[prod[i]]:
                                        follow[prod[i]].add(sym)
                                        changed = True
                                    break
                                elif sym in non_terminals:
                                    for f in first[sym]:
                                        if f != 'ε' and f not in follow[prod[i]]:
                                            follow[prod[i]].add(f)
                                            changed = True
                                    if 'ε' not in first[sym]:
                                        break
                                else:
                                    break
                        else:
                            # Add FOLLOW of nt
                            for f in follow[nt]:
                                if f not in follow[prod[i]]:
                                    follow[prod[i]].add(f)
                                    changed = True
    return follow

# Item class
class Item:
    def __init__(self, lhs, rhs, dot_pos):
        self.lhs = lhs
        self.rhs = rhs
        self.dot_pos = dot_pos

    def __eq__(self, other):
        return self.lhs == other.lhs and self.rhs == other.rhs and self.dot_pos == other.dot_pos

    def __hash__(self):
        return hash((self.lhs, tuple(self.rhs), self.dot_pos))

    def __repr__(self):
        rhs_str = ' '.join(self.rhs[:self.dot_pos] + ['.'] + self.rhs[self.dot_pos:])
        return f"{self.lhs} -> {rhs_str}"

# Function to compute closure
def closure(items, productions):
    closure_set = set(items)
    changed = True
    while changed:
        changed = False
        new_items = set()
        for item in closure_set:
            if item.dot_pos < len(item.rhs) and item.rhs[item.dot_pos] in non_terminals:
                nt = item.rhs[item.dot_pos]
                for prod in productions[nt]:
                    new_item = Item(nt, prod, 0)
                    if new_item not in closure_set:
                        new_items.add(new_item)
                        changed = True
        closure_set.update(new_items)
    return closure_set

# Function to compute goto
def goto(items, symbol, productions):
    new_items = set()
    for item in items:
        if item.dot_pos < len(item.rhs) and item.rhs[item.dot_pos] == symbol:
            new_item = Item(item.lhs, item.rhs, item.dot_pos + 1)
            new_items.add(new_item)
    return closure(new_items, productions)

# Compute canonical collection of LR(0) items
def compute_lr0_items(productions):
    start_item = Item("S'", ["E"], 0)
    initial_closure = closure({start_item}, productions)
    states = [initial_closure]
    transitions = {}
    state_id = 0
    while state_id < len(states):
        current_state = states[state_id]
        for symbol in terminals + non_terminals:
            if symbol == "S'":
                continue
            next_state = goto(current_state, symbol, productions)
            if next_state:
                if next_state not in states:
                    states.append(next_state)
                next_id = states.index(next_state)
                transitions[(state_id, symbol)] = next_id
        state_id += 1
    return states, transitions

# Build SLR parsing table
def build_slr_table(states, transitions, follow):
    action = {i: {} for i in range(len(states))}
    goto_table = {i: {} for i in range(len(states))}
    
    for state_id, state in enumerate(states):
        for item in state:
            if item.dot_pos < len(item.rhs):
                symbol = item.rhs[item.dot_pos]
                if symbol in terminals:
                    if (state_id, symbol) in transitions:
                        next_state = transitions[(state_id, symbol)]
                        action[state_id][symbol] = f"s{next_state}"
            else:
                # Reduce
                if item.lhs == "S'":
                    action[state_id]["$"] = "accept"
                else:
                    for terminal in follow[item.lhs]:
                        action[state_id][terminal] = f"r{list(productions.keys()).index(item.lhs) * len(productions[item.lhs]) + productions[item.lhs].index(item.rhs)}"
        
        for symbol in non_terminals:
            if (state_id, symbol) in transitions:
                next_state = transitions[(state_id, symbol)]
                goto_table[state_id][symbol] = next_state
    
    return action, goto_table

# Main function
def main():
    first = compute_first()
    follow = compute_follow(first)
    states, transitions = compute_lr0_items(productions)
    
    action, goto_table = build_slr_table(states, transitions, follow)
    
    print("SLR Parsing Table")
    print("States:", len(states))
    print("\nACTION Table:")
    for state in sorted(action.keys()):
        print(f"State {state}: {action[state]}")
    
    print("\nGOTO Table:")
    for state in sorted(goto_table.keys()):
        print(f"State {state}: {goto_table[state]}")

if __name__ == "__main__":
    main()