
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💜",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #F5F0FF, #EEE5FF, #F9F6FF);
}

.main-title {
    color: #54258A;
    font-size: 34px;
    font-weight: bold;
}

.subtitle {
    color: #8063A5;
    font-size: 16px;
}

div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #FFFFFF, #F0E8FF);
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #DCCAF5;
    box-shadow: 0 3px 10px rgba(90, 45, 140, 0.08);
}

div[data-testid="stMetric"] label {
    color: #76529C;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #54258A;
}

.stButton button {
    background: linear-gradient(90deg, #7942B8, #A16AD6);
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

.stButton button:hover {
    background: #62339A;
    color: white;
}

h1, h2, h3 {
    color: #54258A;
}

[data-testid="stDataFrame"] {
    border: 1px solid #DDC9F3;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- FILE SETUP ----------------

filename = "expenses.csv"

categories = [
    "Food",
    "Travel",
    "Shopping",
    "Education",
    "Other"
]

if not os.path.exists(filename):

    df = pd.DataFrame(
        columns=[
            "Date",
            "Category",
            "Amount",
            "Description"
        ]
    )

    df.to_csv(filename, index=False)


# ---------------- LOAD DATA ----------------

def load_data():

    df = pd.read_csv(filename)

    for col in ["Date", "Category", "Amount", "Description"]:
        if col not in df.columns:
            df[col] = ""

    df["Category"] = (
        df["Category"]
        .fillna("Other")
        .astype(str)
        .str.strip()
        .replace("", "Other")
    )

    df["Description"] = (
        df["Description"]
        .fillna("")
        .astype(str)
    )

    df["Amount"] = pd.to_numeric(
        df["Amount"],
        errors="coerce"
    ).fillna(0)

    df["Date"] = pd.to_datetime(
        df["Date"],
        dayfirst=True,
        errors="coerce"
    )

    return df


def save_data(df):
    df.to_csv(filename, index=False)


data = load_data()


# ---------------- TOP NAVIGATION ----------------

st.markdown(
    '<p class="main-title">💜 Personal Expense Tracker</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Smart way to manage your daily expenses.</p>',
    unsafe_allow_html=True
)

page = st.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Expense",
        "All Expenses",
        "Edit Expense",
        "Delete Expense",
        "Monthly Reports"
    ],
    horizontal=True,
    label_visibility="collapsed"
)

st.markdown("---")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.header("📊 Dashboard Overview")

    total = data["Amount"].sum()

    today = pd.Timestamp.today()

    current_month_data = data[
        (data["Date"].dt.month == today.month) &
        (data["Date"].dt.year == today.year)
    ]

    monthly_total = current_month_data["Amount"].sum()

    count = len(data)

    average = total / count if count > 0 else 0

    # Summary Cards

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "💰 Total Expenses",
            f"₹{total:,.2f}"
        )

    with col2:
        st.metric(
            "📅 This Month",
            f"₹{monthly_total:,.2f}"
        )

    with col3:
        st.metric(
            "🧾 Transactions",
            count
        )

    with col4:
        st.metric(
            "📈 Average Expense",
            f"₹{average:,.2f}"
        )

    st.markdown("---")

    if not data.empty:

        category_data = data.groupby(
            "Category"
        )["Amount"].sum()

        col1, col2 = st.columns(2)

        # Bar Chart

        with col1:

            st.subheader("📊 Expenses by Category")

            st.bar_chart(
                category_data,
                color="#9661CF"
            )

        # Pie Chart

        with col2:

            st.subheader("🥧 Expense Distribution")

            fig, ax = plt.subplots(figsize=(5, 4))

            ax.pie(
                category_data,
                labels=category_data.index,
                autopct="%1.1f%%",
                startangle=90
            )

            ax.set_title("Category-wise Expenses")

            st.pyplot(fig)

            plt.close(fig)

        st.markdown("---")

        st.subheader("🧾 Recent Expenses")

        recent = data.sort_values(
            "Date",
            ascending=False
        ).head(5).copy()

        recent["Date"] = recent["Date"].dt.strftime(
            "%d-%m-%Y"
        )

        st.dataframe(
            recent,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("No expenses available. Add your first expense!")


# ---------------- ADD EXPENSE ----------------

elif page == "Add Expense":

    st.header("➕ Add New Expense")

    with st.form("add_form"):

        date = st.date_input(
            "Select Date"
        )

        category = st.selectbox(
            "Select Category",
            categories
        )

        amount = st.number_input(
            "Enter Amount (₹)",
            min_value=1.0,
            step=100.0
        )

        description = st.text_input(
            "Enter Description"
        )

        submit = st.form_submit_button(
            "Add Expense"
        )

        if submit:

            new_data = pd.DataFrame([{
                "Date": pd.Timestamp(date),
                "Category": category,
                "Amount": amount,
                "Description": description
            }])

            data = pd.concat(
                [data, new_data],
                ignore_index=True
            )

            save_data(data)

            st.success("Expense added successfully!")

            st.rerun()


# ---------------- ALL EXPENSES ----------------

elif page == "All Expenses":

    st.header("📋 All Expenses")

    if not data.empty:

        search = st.text_input(
            "🔍 Search by description or category"
        )

        filtered = data.copy()

        if search:

            filtered = filtered[
                filtered["Category"].str.contains(
                    search,
                    case=False,
                    na=False
                ) |
                filtered["Description"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        category_filter = st.selectbox(
            "Filter by Category",
            ["All"] + categories
        )

        if category_filter != "All":

            filtered = filtered[
                filtered["Category"] == category_filter
            ]

        display = filtered.copy()

        display["Date"] = display["Date"].dt.strftime(
            "%d-%m-%Y"
        )

        st.dataframe(
            display,
            width="stretch",
            hide_index=True
        )

        st.write("Total records:", len(filtered))

    else:

        st.info("No expenses available.")


# ---------------- EDIT EXPENSE ----------------

elif page == "Edit Expense":

    st.header("✏️ Edit Expense")

    if not data.empty:

        index = st.selectbox(
            "Select Expense",
            data.index,
            format_func=lambda i:
            f"{i+1}. {data.loc[i, 'Category']} - ₹{data.loc[i, 'Amount']}"
        )

        current_category = str(
            data.loc[index, "Category"]
        ).strip()

        if current_category not in categories:
            current_category = "Other"

        with st.form("edit_form"):

            old_date = data.loc[index, "Date"]

            edit_date = st.date_input(
                "Select Date",
                value=(
                    old_date.date()
                    if pd.notna(old_date)
                    else pd.Timestamp.today().date()
                )
            )

            edit_category = st.selectbox(
                "Select Category",
                categories,
                index=categories.index(current_category)
            )

            edit_amount = st.number_input(
                "Enter Amount",
                min_value=1.0,
                value=max(
                    1.0,
                    float(data.loc[index, "Amount"])
                )
            )

            edit_description = st.text_input(
                "Enter Description",
                value=str(data.loc[index, "Description"])
            )

            update = st.form_submit_button(
                "Update Expense"
            )

            if update:

                data.loc[index, "Date"] = pd.Timestamp(edit_date)
                data.loc[index, "Category"] = edit_category
                data.loc[index, "Amount"] = edit_amount
                data.loc[index, "Description"] = edit_description

                save_data(data)

                st.success("Expense updated successfully!")

                st.rerun()

    else:

        st.info("No expenses available to edit.")


# ---------------- DELETE EXPENSE ----------------

elif page == "Delete Expense":

    st.header("🗑️ Delete Expense")

    if not data.empty:

        delete_index = st.selectbox(
            "Select Expense to Delete",
            data.index,
            format_func=lambda i:
            f"{i+1}. {data.loc[i, 'Category']} - ₹{data.loc[i, 'Amount']}"
        )

        confirm = st.checkbox(
            "Confirm deletion"
        )

        if st.button("Delete Expense"):

            if confirm:

                data = data.drop(
                    delete_index
                ).reset_index(drop=True)

                save_data(data)

                st.success("Expense deleted successfully!")

                st.rerun()

            else:

                st.error("Please confirm before deleting.")

    else:

        st.info("No expenses available to delete.")


# ---------------- MONTHLY REPORTS ----------------

elif page == "Monthly Reports":

    st.header("📅 Monthly Expense Reports")

    monthly_data = data.dropna(
        subset=["Date"]
    ).copy()

    if not monthly_data.empty:

        monthly_data["Month"] = (
            monthly_data["Date"].dt.strftime("%Y-%m")
        )

        months = sorted(
            monthly_data["Month"].unique(),
            reverse=True
        )

        selected_month = st.selectbox(
            "Select Month",
            months
        )

        report = monthly_data[
            monthly_data["Month"] == selected_month
        ]

        monthly_total = report["Amount"].sum()

        st.metric(
            "Monthly Total Expenses",
            f"₹{monthly_total:,.2f}"
        )

        st.subheader("Category-wise Expenses")

        category_report = report.groupby(
            "Category"
        )["Amount"].sum()

        st.bar_chart(
            category_report,
            color="#9661CF"
        )

        st.subheader("Monthly Expense Details")

        display = report[
            ["Date", "Category", "Amount", "Description"]
        ].copy()

        display["Date"] = display["Date"].dt.strftime(
            "%d-%m-%Y"
        )

        st.dataframe(
            display,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("No monthly reports available.")


# ---------------- DOWNLOAD CSV ----------------

st.markdown("---")

st.subheader("⬇️ Download Expenses")

download_data = data.copy()

download_data["Date"] = (
    download_data["Date"].dt.strftime("%d-%m-%Y")
)

csv = download_data.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="💜 Download Expenses CSV",
    data=csv,
    file_name="my_expenses.csv",
    mime="text/csv"
)

st.markdown(
    "<center>Made with 💜 using Python and Streamlit</center>",
    unsafe_allow_html=True
)
