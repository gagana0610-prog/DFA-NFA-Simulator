import networkx as nx
import matplotlib.pyplot as plt


def draw_automaton(states, transitions, initial_state, final_states):

    G = nx.DiGraph()

    # Add all states
    for state in states:
        G.add_node(state)

    # Add transitions
    edge_labels = {}

    for (source, symbol), destinations in transitions.items():

        if isinstance(destinations, str):
            destinations = {destinations}

        for destination in destinations:

            G.add_edge(source, destination)

            key = (source, destination)

            if key not in edge_labels:
                edge_labels[key] = []

            edge_labels[key].append(symbol)

    # Create graph layout
    pos = nx.spring_layout(G, seed=42)

    fig, ax = plt.subplots(figsize=(10, 6))

    # Draw normal states
    normal_states = states - final_states

    nx.draw_networkx_nodes(
        G, pos,
        nodelist=list(normal_states),
        node_color="skyblue",
        node_size=2200,
        edgecolors="black",
        ax=ax
    )

    # Draw final states with double circles
    nx.draw_networkx_nodes(
        G, pos,
        nodelist=list(final_states),
        node_color="lightgreen",
        node_size=2200,
        edgecolors="black",
        linewidths=2,
        ax=ax
    )

    nx.draw_networkx_nodes(
        G, pos,
        nodelist=list(final_states),
        node_color="none",
        node_size=1900,
        edgecolors="black",
        linewidths=1.5,
        ax=ax
    )

    # Draw state names
    nx.draw_networkx_labels(
        G, pos,
        font_size=12,
        font_weight="bold",
        ax=ax
    )

    # Draw transitions
    nx.draw_networkx_edges(
        G, pos,
        arrows=True,
        arrowstyle="-|>",
        arrowsize=22,
        connectionstyle="arc3,rad=0.12",
        ax=ax
    )

    # Draw transition labels
    formatted_labels = {
        key: ", ".join(symbols)
        for key, symbols in edge_labels.items()
    }

    nx.draw_networkx_edge_labels(
        G, pos,
        edge_labels=formatted_labels,
        font_size=11,
        font_color="red",
        label_pos=0.5,
        ax=ax
    )

    # Draw initial state arrow
    x, y = pos[initial_state]

    ax.annotate(
        "",
        xy=(x, y),
        xytext=(x - 0.35, y + 0.35),
        arrowprops=dict(
            arrowstyle="->",
            color="red",
            lw=2
        )
    )

    ax.set_title(
        "Finite Automata State Transition Diagram",
        fontsize=15
    )

    ax.axis("off")

    plt.tight_layout()

    return fig