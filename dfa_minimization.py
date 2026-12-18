def minimize_dfa(states, alphabet, transitions,
                 initial_state, final_states):

    # Step 1: Find reachable states

    reachable = {initial_state}
    stack = [initial_state]

    while stack:

        current = stack.pop()

        for symbol in alphabet:

            next_state = transitions[(current, symbol)]

            if next_state not in reachable:

                reachable.add(next_state)
                stack.append(next_state)

    # Remove unreachable states

    states = reachable

    final_states = final_states.intersection(states)

    # Step 2: Initial partition

    partitions = []

    non_final = states - final_states

    if non_final:
        partitions.append(non_final)

    if final_states:
        partitions.append(final_states)

    # Step 3: Refine partitions

    changed = True

    while changed:

        changed = False
        new_partitions = []

        for group in partitions:

            groups = {}

            for state in group:

                signature = []

                for symbol in sorted(alphabet):

                    destination = transitions[(state, symbol)]

                    for index, partition in enumerate(partitions):

                        if destination in partition:

                            signature.append(index)
                            break

                signature = tuple(signature)

                if signature not in groups:

                    groups[signature] = set()

                groups[signature].add(state)

            new_partitions.extend(groups.values())

            if len(groups) > 1:
                changed = True

        partitions = new_partitions

    # Step 4: Create minimized states

    minimized_states = set()
    minimized_transitions = {}
    minimized_final_states = set()

    state_mapping = {}

    for index, group in enumerate(partitions):

        new_state = "M" + str(index)

        minimized_states.add(new_state)

        for old_state in group:

            state_mapping[old_state] = new_state

        if group.intersection(final_states):

            minimized_final_states.add(new_state)

    # Step 5: Generate minimized transitions

    for group in partitions:

        representative = next(iter(group))

        source = state_mapping[representative]

        for symbol in alphabet:

            destination = transitions[
                (representative, symbol)
            ]

            new_destination = state_mapping[destination]

            minimized_transitions[
                (source, symbol)
            ] = new_destination

    # Step 6: Minimized initial state

    minimized_initial_state = state_mapping[initial_state]

    return (
        minimized_states,
        minimized_transitions,
        minimized_initial_state,
        minimized_final_states,
        partitions
    )