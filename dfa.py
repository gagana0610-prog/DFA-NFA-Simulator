class DFA:

    def __init__(self, states, alphabet, transitions,
                 initial_state, final_states):

        self.states = states
        self.alphabet = alphabet
        self.transitions = transitions
        self.initial_state = initial_state
        self.final_states = final_states

    def simulate(self, input_string):

        current_state = self.initial_state

        steps = [current_state]

        for symbol in input_string:

            if symbol not in self.alphabet:

                return False, steps, f"Invalid symbol: {symbol}"

            key = (current_state, symbol)

            if key not in self.transitions:

                return False, steps, "Transition not defined"

            current_state = self.transitions[key]

            steps.append(current_state)

        accepted = current_state in self.final_states

        message = "Accepted" if accepted else "Rejected"

        return accepted, steps, message