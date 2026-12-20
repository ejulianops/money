# --- Imports ---------------------------------------------------------------
import datetime # standard library
import streamlit as st # Streamlit: the web UI framework.
from sqlalchemy import text # SQLAlchemy's text() wrapper.
from db import get_connection, init_db # Local module.

# --- Startup ---------------------------------------------------------------
init_db() # Ensure the schema exists.
conn = get_connection() # Grab the shared SQL connection.

# --- Page header -----------------------------------------------------------
st.title("Money Tracker")

# --- Input form ------------------------------------------------------------
with st.form("entry_form", clear_on_submit=True):
    # "entry_form" is a stable key identifying this form.

    date = st.date_input("Date", datetime.date.today())
    # Date picker, defaulting to today. Returns a datetime.date object.
    # On mobile this opens the native date picker.

    amount = st.number_input("Amount", step=0.01, format="%.2f")
    # Numeric input, incrementing by 0.01, displayed with two decimals.
    # Returns a float. Negative values are allowed.

    note = st.text_input("Note")
    # Free-text single-line input.

    submitted = st.form_submit_button("Add")
    # The submit button.

    if submitted:
        # --- Insert path -----------------------------------------------

        with conn.session as s:
            # SQLAlchemy Session context manager.

            s.execute(
                text("INSERT INTO transactions (date, amount, note) "
                     "VALUES (:date, :amount, :note)"),

                {"date": date, "amount": amount, "note": note},
                # psycopg/SQLAlchemy convert these to Postgres types.
            )
            s.commit()
            # Without this, the INSERT would be rolled back when the session closes.

        st.success("Added")
        # The "Recent" table below will already include the new row (ttl=0).


# --- Recent transactions table ---------------------------------------------

st.subheader("Recent")
# Smaller section heading above the table.

df = conn.query(
    # returns a pandas DataFrame.
    "SELECT date, amount, note FROM transactions ORDER BY date DESC, id DESC",
    ttl=0,
    # ttl=0 disables Streamlit's query cache. Without it, a new row would not appear until the cache (10 minutes default) expired.
)


if df.empty:
    st.write("Nothing yet.")
    # Empty state before any transactions exist.

else:
    st.dataframe(df, use_container_width=True, hide_index=True)
    # Render the DataFrame as an interactive table.
