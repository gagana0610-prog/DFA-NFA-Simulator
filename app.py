import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from dfa_minimization import minimize_dfa

from dfa import DFA
from nfa import NFA
from visualization import draw_automaton


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="DFA & NFA Simulator",
    page_icon="🔄",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

if "history" not in st.session_state:
    st.session_state.history = []


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0d1b2a;
    color: white;
}

h1, h2, h3 {
    color: #00d4aa;
}

.stButton>button {
    background-color: #00d4aa;
    color: black;
    border-radius: 8px;
    font-weight: bold;
}

[data-testid="stSidebar"] {
    background-color: #1a2f45;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.title("🔄 DFA & NFA Simulator")

st.markdown(
    "### Advanced Interactive Automata Learning Platform"
)

st.write(
    "Create automata, simulate input strings, "
    "visualize state transitions and compare automata."
)

st.divider()


# ==========================================
# NAVIGATION
# ==========================================

# ==========================================
# NAVIGATION
# ==========================================

st.sidebar.title("⚙️ Navigation")

module = st.sidebar.radio(
    "Select Module",
    [
        "Home",
        "DFA Simulator",
        "NFA Simulator",
        "Simulation History",
        "DFA vs NFA Comparison",
        "DFA Minimization",
        "About"
    ]
)

# ==========================================
# HISTORY FUNCTION
# ==========================================

def save_history(automata_type, input_string, result, steps):

    st.session_state.history.append({

        "Automata": automata_type,

        "Input String": input_string if input_string else "ε",

        "Result": result,

        "State Path": " → ".join(
            str(step) for step in steps
        )

    })


# ==========================================
# HOME PAGE
# ==========================================

if module == "Home":

    st.header("Welcome to Automata Simulator")

    st.write(
        "Explore the fundamental concepts of "
        "Formal Languages and Automata Theory."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("🔵 DFA")

        st.info("""
        Deterministic Finite Automaton

        - Exactly one transition for each state-symbol pair.
        - Only one active state at a time.
        - Deterministic execution.
        """)

    with col2:

        st.subheader("🟢 NFA")

        st.info("""
        Non-Deterministic Finite Automaton

        - Multiple possible transitions.
        - Multiple active states.
        - Supports epsilon transitions.
        """)

    st.divider()

    st.subheader("Project Dashboard")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Automata Types", "2")

    with col2:
        st.metric(
            "Simulations Completed",
            len(st.session_state.history)
        )

    with col3:
        st.metric("Visualization", "Enabled")

    st.success(
        "Choose a module from the sidebar to get started."
    )


# ==========================================
# DFA SIMULATOR
# ==========================================

elif module == "DFA Simulator":

    st.header("🔵 DFA Simulator")

    with st.form("dfa_form"):

        states_input = st.text_input(
            "States",
            "q0,q1"
        )

        alphabet_input = st.text_input(
            "Alphabet",
            "0,1"
        )

        initial_state = st.text_input(
            "Initial State",
            "q0"
        )

        final_states_input = st.text_input(
            "Final States",
            "q1"
        )

        transitions_input = st.text_area(
            "Transitions",
            """q0,0,q0
q0,1,q1
q1,0,q0
q1,1,q1""",
            height=150
        )

        input_string = st.text_input(
            "Input String",
            "101"
        )

        submitted = st.form_submit_button(
            "▶ Run DFA"
        )

    if submitted:

        try:

            states = {
                x.strip()
                for x in states_input.split(",")
                if x.strip()
            }

            alphabet = {
                x.strip()
                for x in alphabet_input.split(",")
                if x.strip()
            }

            final_states = {
                x.strip()
                for x in final_states_input.split(",")
                if x.strip()
            }

            initial_state = initial_state.strip()

            if not states or not alphabet:
                raise ValueError("States and alphabet cannot be empty.")

            if any(len(symbol) != 1 for symbol in alphabet):
                raise ValueError("Each alphabet symbol must be one character.")

            if initial_state not in states:
                raise ValueError("Invalid initial state.")

            if not final_states.issubset(states):
                raise ValueError("Invalid final states.")

            transitions = {}

            for line in transitions_input.strip().splitlines():

                if not line.strip():
                    continue

                parts = [x.strip() for x in line.split(",")]

                if len(parts) != 3:
                    raise ValueError("Invalid transition format: " + line)

                source, symbol, destination = parts

                if source not in states or destination not in states:
                    raise ValueError("Unknown state: " + line)

                if symbol not in alphabet:
                    raise ValueError("Invalid alphabet symbol: " + symbol)

                key = (source, symbol)

                if key in transitions:
                    raise ValueError("Duplicate DFA transition: " + line)

                transitions[key] = destination

            missing = []

            for state in states:
                for symbol in alphabet:

                    if (state, symbol) not in transitions:
                        missing.append(f"{state} on {symbol}")

            if missing:
                raise ValueError(
                    "Missing transitions: " + ", ".join(missing)
                )

            dfa = DFA(
                states,
                alphabet,
                transitions,
                initial_state,
                final_states
            )

            accepted, steps, message = dfa.simulate(input_string)

            st.divider()

            if accepted:
                st.success("ACCEPTED")
            else:
                st.error("REJECTED - " + message)

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Input",
                input_string if input_string else "ε"
            )

            col2.metric("Initial State", initial_state)

            col3.metric("Final State", steps[-1])

            st.subheader("Execution Steps")

            execution_data = []

            for index, symbol in enumerate(input_string):

                current = steps[index]
                next_state = steps[index + 1]

                execution_data.append({

                    "Step": index + 1,
                    "Current State": current,
                    "Input Symbol": symbol,
                    "Next State": next_state

                })

            if execution_data:

                st.dataframe(
                    pd.DataFrame(execution_data),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("Empty input string: no transitions performed.")

            st.write("State Path")

            st.code(" → ".join(steps))

            save_history(
                "DFA",
                input_string,
                message,
                steps
            )

            st.subheader("DFA State Diagram")

            fig = draw_automaton(
                states,
                transitions,
                initial_state,
                final_states
            )

            st.pyplot(fig)

            plt.close(fig)

        except ValueError as error:

            st.error(str(error))


# ==========================================
# NFA SIMULATOR
# ==========================================

elif module == "NFA Simulator":

    st.header("🟢 NFA Simulator")

    with st.form("nfa_form"):

        states_input = st.text_input(
            "States",
            "q0,q1,q2"
        )

        alphabet_input = st.text_input(
            "Alphabet",
            "0,1"
        )

        initial_state = st.text_input(
            "Initial State",
            "q0"
        )

        final_states_input = st.text_input(
            "Final States",
            "q2"
        )

        transitions_input = st.text_area(
            "Transitions",
            """q0,0,q0
q0,0,q1
q0,1,q0
q1,1,q2""",
            height=180
        )

        input_string = st.text_input(
            "Input String",
            "01"
        )

        submitted = st.form_submit_button(
            "▶ Run NFA"
        )

    if submitted:

        try:

            states = {
                x.strip()
                for x in states_input.split(",")
                if x.strip()
            }

            alphabet = {
                x.strip()
                for x in alphabet_input.split(",")
                if x.strip()
            }

            final_states = {
                x.strip()
                for x in final_states_input.split(",")
                if x.strip()
            }

            initial_state = initial_state.strip()

            if not states or not alphabet:
                raise ValueError("States and alphabet cannot be empty.")

            if any(len(symbol) != 1 for symbol in alphabet):
                raise ValueError("Each alphabet symbol must be one character.")

            if initial_state not in states:
                raise ValueError("Invalid initial state.")

            if not final_states.issubset(states):
                raise ValueError("Invalid final states.")

            transitions = {}

            for line in transitions_input.strip().splitlines():

                if not line.strip():
                    continue

                parts = [x.strip() for x in line.split(",")]

                if len(parts) != 3:
                    raise ValueError("Invalid transition format: " + line)

                source, symbol, destination = parts

                if symbol.lower() in ("eps", "epsilon"):
                    symbol = "ε"

                if source not in states or destination not in states:
                    raise ValueError("Unknown state: " + line)

                if symbol != "ε" and symbol not in alphabet:
                    raise ValueError("Invalid alphabet symbol: " + symbol)

                key = (source, symbol)

                if key not in transitions:
                    transitions[key] = set()

                transitions[key].add(destination)

            nfa = NFA(
                states,
                alphabet,
                transitions,
                initial_state,
                final_states
            )

            accepted, steps, message = nfa.simulate(input_string)

            st.divider()

            if accepted:
                st.success("ACCEPTED")
            else:
                st.error("REJECTED - " + message)

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Input",
                input_string if input_string else "ε"
            )

            col2.metric("Initial State", initial_state)

            col3.metric("Active States", len(steps[-1]))

            st.subheader("Execution Steps")

            execution_data = []

            for index, active_states in enumerate(steps):

                symbol = (
                    "Initial"
                    if index == 0
                    else input_string[index - 1]
                )

                execution_data.append({

                    "Step": index,
                    "Input Symbol": symbol,
                    "Active States": ", ".join(sorted(active_states))

                })

            st.dataframe(
                pd.DataFrame(execution_data),
                use_container_width=True,
                hide_index=True
            )

            st.write("Final Active States:", steps[-1])

            if steps[-1].intersection(final_states):
                st.success("An accepting state was reached.")
            else:
                st.error("No accepting state was reached.")

            save_history(
                "NFA",
                input_string,
                message,
                steps
            )

            st.subheader("NFA State Diagram")

            fig = draw_automaton(
                states,
                transitions,
                initial_state,
                final_states
            )

            st.pyplot(fig)

            plt.close(fig)

        except ValueError as error:

            st.error(str(error))


# ==========================================
# SIMULATION HISTORY
# ==========================================

elif module == "Simulation History":

    st.header("📜 Simulation History")

    st.write(
        "View all DFA and NFA simulations performed "
        "during the current application session."
    )

    history = st.session_state.history

    if history:

        df = pd.DataFrame(history)

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Total Simulations",
                len(history)
            )

        with col2:

            accepted_count = sum(
                1 for item in history
                if item["Result"] == "Accepted"
            )

            st.metric(
                "Accepted Strings",
                accepted_count
            )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇ Download History as CSV",
            csv,
            "simulation_history.csv",
            "text/csv"
        )

        if st.button("Clear Simulation History"):

            st.session_state.history = []

            st.rerun()

    else:

        st.info(
            "No simulations available. "
            "Run DFA or NFA simulations first."
        )


# ==========================================
# DFA VS NFA COMPARISON
# ==========================================

elif module == "DFA vs NFA Comparison":

    st.header("⚖️ DFA vs NFA Comparison")

    st.write(
        "Understand the differences between "
        "Deterministic and Non-Deterministic Finite Automata."
    )

    comparison_data = {

        "Parameter": [
            "Full Form",
            "Transition",
            "Active States",
            "Transition Function",
            "Epsilon Transition",
            "Execution Path",
            "Acceptance",
            "Computational Power"
        ],

        "DFA": [
            "Deterministic Finite Automaton",
            "Exactly one transition for each state-symbol pair",
            "One active state",
            "δ: Q × Σ → Q",
            "Not allowed",
            "Exactly one computation path",
            "Final state reached after consuming input",
            "Equivalent to NFA"
        ],

        "NFA": [
            "Non-Deterministic Finite Automaton",
            "Zero, one or multiple transitions",
            "Multiple possible active states",
            "δ: Q × Σ → P(Q)",
            "Allowed in ε-NFA",
            "Multiple possible computation paths",
            "At least one path reaches a final state",
            "Equivalent to DFA"
        ]

    }

    df = pd.DataFrame(comparison_data)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Important FLAT Concepts")

    with st.expander("What is DFA?"):

        st.write("""
        A Deterministic Finite Automaton is a finite-state
        machine where every state has exactly one transition
        for each input symbol.

        It follows only one path during execution.
        """)

    with st.expander("What is NFA?"):

        st.write("""
        A Non-Deterministic Finite Automaton can have
        multiple possible transitions for the same
        input symbol.

        A string is accepted if at least one possible
        computation path reaches a final state.
        """)

    with st.expander("Are DFA and NFA equally powerful?"):

        st.write("""
        Yes. DFA and NFA have equivalent computational
        power.

        Both recognize exactly the regular languages.
        Every NFA can be converted into an equivalent DFA.
        """)

    st.success(
        "Both DFA and NFA recognize regular languages."
    )
# ==========================================
# DFA MINIMIZATION
# ==========================================

elif module == "DFA Minimization":

    st.header("⚡ DFA Minimization")

    st.write(
        "Reduce the number of DFA states "
        "using the Partition Refinement Algorithm."
    )

    with st.form("minimization_form"):

        states_input = st.text_input(
            "States",
            "q0,q1,q2,q3"
        )

        alphabet_input = st.text_input(
            "Alphabet",
            "0,1"
        )

        initial_state = st.text_input(
            "Initial State",
            "q0"
        )

        final_states_input = st.text_input(
            "Final States",
            "q2,q3"
        )

        transitions_input = st.text_area(
            "Transition Table",
            """q0,0,q1
q0,1,q2
q1,0,q0
q1,1,q3
q2,0,q2
q2,1,q2
q3,0,q3
q3,1,q3"""
        )

        submitted = st.form_submit_button(
            "Minimize DFA"
        )

    if submitted:

        try:

            states = {
                x.strip()
                for x in states_input.split(",")
                if x.strip()
            }

            alphabet = {
                x.strip()
                for x in alphabet_input.split(",")
                if x.strip()
            }

            final_states = {
                x.strip()
                for x in final_states_input.split(",")
                if x.strip()
            }

            initial_state = initial_state.strip()

            if not states or not alphabet:
                raise ValueError("States and alphabet cannot be empty.")

            if any(len(symbol) != 1 for symbol in alphabet):
                raise ValueError("Each alphabet symbol must be one character.")

            if initial_state not in states:
                raise ValueError("Invalid initial state.")

            if not final_states.issubset(states):
                raise ValueError("Invalid final states.")

            transitions = {}

            for line in transitions_input.strip().splitlines():

                if not line.strip():
                    continue

                parts = [x.strip() for x in line.split(",")]

                if len(parts) != 3:
                    raise ValueError("Invalid transition format.")

                source, symbol, destination = parts

                if source not in states or destination not in states:
                    raise ValueError("Unknown state in transition.")

                if symbol not in alphabet:
                    raise ValueError("Invalid alphabet symbol.")

                key = (source, symbol)

                if key in transitions:
                    raise ValueError("Duplicate transition.")

                transitions[key] = destination

            for state in states:
                for symbol in alphabet:

                    if (state, symbol) not in transitions:
                        raise ValueError(
                            f"Missing transition for {state} on {symbol}"
                        )

            # Run minimization

            result = minimize_dfa(
                states,
                alphabet,
                transitions,
                initial_state,
                final_states
            )

            (
                minimized_states,
                minimized_transitions,
                minimized_initial,
                minimized_final,
                partitions
            ) = result

            st.divider()

            st.subheader("Minimization Results")

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Original States",
                    len(states)
                )

            with col2:

                st.metric(
                    "Minimized States",
                    len(minimized_states)
                )

            st.success(
                f"Number of states reduced by "
                f"{len(states) - len(minimized_states)}"
            )

            st.subheader("Equivalent State Groups")

            for index, group in enumerate(partitions):

                st.write(
                    f"Group {index + 1}: "
                    + ", ".join(sorted(group))
                )

            st.subheader("Minimized Transition Table")

            minimized_data = []

            for state in sorted(minimized_states):

                row = {"State": state}

                for symbol in sorted(alphabet):

                    row[symbol] = minimized_transitions[
                        (state, symbol)
                    ]

                minimized_data.append(row)

            st.dataframe(
                pd.DataFrame(minimized_data),
                use_container_width=True,
                hide_index=True
            )

            st.write("Minimized Initial State:", minimized_initial)

            st.write("Minimized Final States:", minimized_final)

            st.subheader("Minimized DFA Diagram")

            fig = draw_automaton(
                minimized_states,
                minimized_transitions,
                minimized_initial,
                minimized_final
            )

            st.pyplot(fig)

            plt.close(fig)

        except ValueError as error:

            st.error(str(error))

# ==========================================
# ABOUT PAGE
# ==========================================

elif module == "About":

    st.header("📚 About This Project")

    st.write("""
    DFA & NFA Simulator is a Formal Languages and
    Automata Theory mini-project.

    It demonstrates the working of finite automata
    through interactive simulations and visualizations.
    """)

    st.subheader("Project Modules")

    modules = [

        "DFA Simulator",
        "NFA Simulator",
        "State Transition Visualization",
        "Simulation History",
        "DFA vs NFA Comparison",
        "Epsilon Transition Support"

    ]

    for item in modules:

        st.write("✅", item)

    st.divider()

    st.subheader("Technologies Used")

    st.write("""
    - Python
    - Streamlit
    - NetworkX
    - Matplotlib
    - Pandas
    """)

    st.success(
        "Developed as a FLAT Mini Project."
    )