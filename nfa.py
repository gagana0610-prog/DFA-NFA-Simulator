class NFA:

    def __init__(self, states, alphabet, transitions,
                 initial_state, final_states):

        self.states = states
        self.alphabet = alphabet
        self.transitions = transitions
        self.initial_state = initial_state
        self.final_states = final_states

    # Find epsilon closure of states
    def epsilon_closure(self, states):

        closure = set(states)
        stack = list(states)

        while stack:

            current = stack.pop()

            for next_state in self.transitions.get(
                (current, "ε"), set()
            ):

                if next_state not in closure:

                    closure.add(next_state)
                    stack.append(next_state)

        return closure

    # NFA simulation
    def simulate(self, input_string):

        current_states = self.epsilon_closure(
            {self.initial_state}
        )

        steps = [current_states]

        for symbol in input_string:

            if symbol not in self.alphabet:

                return False, steps, f"Invalid symbol: {symbol}"

            next_states = set()

            for state in current_states:

                destinations = self.transitions.get(
                    (state, symbol), set()
                )

                next_states.update(destinations)

            current_states = self.epsilon_closure(next_states)

            steps.append(current_states)

        accepted = bool(
            current_states.intersection(self.final_states)
        )

        message = "Accepted" if accepted else "Rejected"

        return accepted, steps, message